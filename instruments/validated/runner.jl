#!/usr/bin/env julia

using IntervalArithmetic
using IntervalRootFinding
using Printf

const MAX_ABS = 1.0e12

function finite64(text)
    value = parse(Float64, text)
    isfinite(value) || error("nonfinite numeric input")
    abs(value) <= MAX_ABS || error("numeric input exceeds bound")
    return value
end

function quadratic(a, b, c, x)
    return a*x*x + b*x + c
end

function print_interval(prefix, value)
    @printf("%s %.17g %.17g\n", prefix, inf(value), sup(value))
end

function enclose_quadratic(args)
    length(args) == 5 || error("enclose_quadratic requires a b c lo hi")
    a, b, c, lo, hi = finite64.(args)
    lo <= hi || error("invalid interval")
    region = interval(lo, hi)
    enclosure = quadratic(a, b, c, region)
    print_interval("enclosure", enclosure)
end

function roots_quadratic(args)
    length(args) == 5 || error("roots_quadratic requires a b c lo hi")
    a, b, c, lo, hi = finite64.(args)
    lo <= hi || error("invalid interval")
    (a != 0.0 || b != 0.0) || error("constant polynomial has no bounded root classification")
    region = interval(lo, hi)
    f(x) = quadratic(a, b, c, x)
    derivative(x) = 2*a*x + b
    found = roots(f, region; contractor=Newton, derivative=derivative,
                  abstol=1e-12, reltol=0.0, max_iteration=100000)
    println("count ", length(found))
    for item in found
        root_region = item.region
        status = String(item.status)
        convergence = String(item.convergence)
        @printf("root %s %s %.17g %.17g\n",
                status, convergence, inf(root_region), sup(root_region))
    end
end

function main()
    isempty(ARGS) && error("operation required")
    operation = ARGS[1]
    rest = ARGS[2:end]
    if operation == "enclose_quadratic"
        enclose_quadratic(rest)
    elseif operation == "roots_quadratic"
        roots_quadratic(rest)
    else
        error("unsupported validated-numerics operation")
    end
end

main()
