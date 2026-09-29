#include "scr_ceres.h"
#include "exponential_model.h"

#include <ceres/ceres.h>
#include <array>
#include <cmath>
#include <cstdint>
#include <limits>
#include <vector>

extern "C" uint32_t scr_ceres_abi_version(void) { return SCR_CERES_ABI_VERSION; }
extern "C" const char* scr_ceres_contract_sha256(void) { return SCR_CERES_CONTRACT_SHA256; }

namespace {

class ResidualCost final : public ceres::SizedCostFunction<1, 3> {
 public:
  ResidualCost(double x, double y) : x_(x), y_(y) {}

  bool Evaluate(double const* const* parameters, double* residuals,
                double** jacobians) const override {
    const double* p = parameters[0];
    residuals[0] = scr_symbolic_residual(p[0], p[1], p[2], x_, y_);
    if (!std::isfinite(residuals[0])) return false;
    if (jacobians != nullptr && jacobians[0] != nullptr) {
      scr_symbolic_jacobian(p[0], p[1], p[2], x_, y_, jacobians[0]);
      for (int i = 0; i < 3; ++i)
        if (!std::isfinite(jacobians[0][i])) return false;
    }
    return true;
  }

 private:
  double x_;
  double y_;
};

double cost(const double* x, const double* y, size_t n, const double* p) {
  double total = 0.0;
  for (size_t i = 0; i < n; ++i) {
    const double residual = scr_symbolic_residual(p[0], p[1], p[2], x[i], y[i]);
    if (!std::isfinite(residual)) return std::numeric_limits<double>::infinity();
    total += 0.5 * residual * residual;
  }
  return total;
}

}  // namespace

// Status: 0 success; 1 null; 2 dimensions; 3 nonfinite input;
// 4 unusable solve; 5 nonfinite result. Outputs commit only on success.
extern "C" int32_t scr_ceres_fit_exponential_v1(
    const double* x, size_t x_len,
    const double* y, size_t y_len,
    const double* initial, size_t initial_len,
    double* parameters, size_t parameters_len,
    double* residuals, size_t residuals_len,
    double* diagnostics, size_t diagnostics_len) {
  if (x_len < 4 || x_len > 4096 || y_len != x_len ||
      initial_len != 3 || parameters_len != 3 ||
      residuals_len != y_len || diagnostics_len != 3) return 2;
  if (!x || !y || !initial || !parameters || !residuals || !diagnostics) return 1;
  for (size_t i = 0; i < x_len; ++i)
    if (!std::isfinite(x[i]) || !std::isfinite(y[i])) return 3;
  for (size_t i = 0; i < 3; ++i)
    if (!std::isfinite(initial[i])) return 3;

  std::array<double, 3> p{initial[0], initial[1], initial[2]};
  const double initial_cost = cost(x, y, x_len, p.data());
  if (!std::isfinite(initial_cost)) return 3;

  ceres::Problem problem;
  for (size_t i = 0; i < x_len; ++i)
    problem.AddResidualBlock(new ResidualCost(x[i], y[i]), nullptr, p.data());
  problem.SetParameterLowerBound(p.data(), 1, -20.0);
  problem.SetParameterUpperBound(p.data(), 1, 20.0);

  ceres::Solver::Options options;
  options.linear_solver_type = ceres::DENSE_QR;
  options.max_num_iterations = 100;
  options.num_threads = 1;
  options.function_tolerance = 1e-12;
  options.gradient_tolerance = 1e-12;
  options.parameter_tolerance = 1e-12;
  options.minimizer_progress_to_stdout = false;

  ceres::Solver::Summary summary;
  ceres::Solve(options, &problem, &summary);
  if (!summary.IsSolutionUsable()) return 4;

  const double final_cost = cost(x, y, x_len, p.data());
  if (!std::isfinite(final_cost)) return 5;
  std::vector<double> local_residuals(x_len);
  for (size_t i = 0; i < x_len; ++i) {
    local_residuals[i] = scr_symbolic_residual(p[0], p[1], p[2], x[i], y[i]);
    if (!std::isfinite(local_residuals[i])) return 5;
  }
  for (double value : p)
    if (!std::isfinite(value)) return 5;

  for (size_t i = 0; i < 3; ++i) parameters[i] = p[i];
  for (size_t i = 0; i < x_len; ++i) residuals[i] = local_residuals[i];
  diagnostics[0] = initial_cost;
  diagnostics[1] = final_cost;
  diagnostics[2] = static_cast<double>(summary.num_successful_steps);
  return 0;
}
