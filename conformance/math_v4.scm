;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;
;; APLCE / LMLM Standard Mathematics & Functional Conformance Suite
;; Version : 4.0.0
;; Project : Aura Programming Languages & Compiler Engineering
;; Runtime : LMLM / KIBS / Aura Scheme
;; Status  : Normative test specification; runtime adapter required for execution
;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;

(version "4.0.0")
(author "Seriki Walter Yakub" "Aura Ecosystem")
(suite "APLCE Mathematics and Functional Conformance")
(runtime "LMLM / KIBS / Aura Scheme")

(def PI 3.141592653589793)
(def TAU (* 2 PI))
(def E 2.718281828459045)
(def EPSILON 0.0000000001)

;; Combined tolerance: |a-b| <= EPSILON * max(1, |a|, |b|)
(def (approx= a b)
  (<= (abs (- a b))
      (* EPSILON (max 1 (abs a) (abs b)))))

;; Deterministic adjacency order for BFS/DFS.
(def graph
  '((A B C)
    (B A D)
    (C A E)
    (D B E)
    (E C D)))

;; Weighted undirected graph with nonnegative weights.
(def weighted-graph
  '((A (B 2) (C 1))
    (B (A 2) (C 2) (D 3))
    (C (A 1) (B 2) (E 2))
    (D (B 3) (E 5))
    (E (C 2) (D 5))))

;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;
;; MATHEMATICS — EQUALITY, ORDER, ARITHMETIC
;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;

(test "Numeric Equality"
  ("Integer and float equivalence"
    (and (= 1 1.0) (= 1.0 1) (= 1.0 1.0)))
  ("Unequal values"
    (and (not (= 1 2)) (not (= 1.6 -312542))))
  ("Ordered comparisons"
    (and (!= 1 2) (< 2 5) (> 10 5) (<= 5 5) (>= 8 8))))

(test "Arithmetic"
  ("Addition subtraction multiplication"
    (and (= (+ 5 7) 12) (= (- 10 6) 4)
         (= (* 8 4) 32) (= (+ 1 2 3 4 5) 15)))
  ("Division"
    (and (= (/ 8 2) 4)
         (approx= (/ 3 2.0) 1.5)
         (approx= (/ 3.0 2) 1.5)
         (approx= (/ 3.0 2.0) 1.5)))
  ("Truncating integer division"
    (and (= (div 9 2) 4) (= (div -9 2) -4)))
  ("Remainder"
    (and (= (% 17 5) 2) (= (% 24 8) 0)))
  ("Division by zero raises the specified exception"
    (throws? (fn () (/ 1 0)) DivideByZero)))

(test "Powers Roots and Logarithms"
  ("Exponentiation"
    (and (= (^ 2 10) 1024) (= (^ 5 0) 1)
         (approx= (^ 9 0.5) 3)))
  ("Roots"
    (and (= (sqrt 81) 9) (approx= (cbrt 27) 3)))
  ("Logarithms and exponentials"
    (and (approx= (ln E) 1) (approx= (log10 1000) 3)
         (approx= (exp 1) E)))
  ("Exponent laws"
    (and (= (* (^ 2 3) (^ 2 2)) (^ 2 (+ 3 2)))
         (= (/ (^ 5 4) (^ 5 2)) (^ 5 (- 4 2))))))

(test "Absolute Values Rounding and Bounds"
  ("Absolute values"
    (and (= (abs -50) 50) (= (abs 50) 50)))
  ("Floor ceiling and ties-away rounding"
    (and (= (floor 4.9) 4) (= (ceil 4.1) 5)
         (= (round 4.5) 5) (= (round -4.5) -5)))
  ("Minimum maximum and clamp"
    (and (= (min 5 1 8) 1) (= (max 5 1 8) 8)
         (= (clamp 15 0 10) 10))))

;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;
;; ALGEBRA AND POLYNOMIALS
;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;

(test "Algebra"
  ("Linear equation ax = b"
    (= (solve-linear 2 4) 2))
  ("Quadratic roots"
    (equal? (quadratic-roots 1 -5 6) '(2 3)))
  ("Polynomial evaluation, descending coefficients"
    (= (poly '(2 0 -3 5) 2) 15))
  ("Polynomial derivative"
    (equal? (poly-derivative '(3 2 1)) '(6 2)))
  ("Polynomial antiderivative with zero constant"
    (equal? (poly-integral '(6 2)) '(3 2 0))))

;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;
;; TRIGONOMETRY AND CALCULUS
;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;

(test "Trigonometry"
  ("Basic functions in radians"
    (and (approx= (sin (/ PI 2)) 1)
         (approx= (cos 0) 1)
         (approx= (tan (/ PI 4)) 1)))
  ("Inverse trigonometry"
    (and (approx= (asin 1) (/ PI 2))
         (approx= (acos 1) 0)
         (approx= (atan 1) (/ PI 4))))
  ("Hyperbolic functions"
    (and (approx= (sinh 0) 0) (approx= (cosh 0) 1))))

(test "Calculus"
  ("Sine over x limit"
    (approx= (limit (fn (x) (/ (sin x) x)) 0) 1))
  ("First derivative"
    (approx= (differentiate (fn (x) (* x x)) 3) 6))
  ("Definite integral"
    (approx= (integrate (fn (x) x) 0 2) 2))
  ("Second derivative"
    (approx= (differentiate2 (fn (x) (^ x 3)) 2) 12)))

;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;
;; NUMBER THEORY, COMBINATORICS, PROBABILITY
;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;

(test "Number Theory"
  ("Prime classification"
    (and (prime? 2) (prime? 97) (not (prime? 1)) (not (prime? 100))))
  ("Greatest common divisor and least common multiple"
    (and (= (gcd 18 24) 6) (= (lcm 18 24) 72)))
  ("Factorial boundary"
    (and (= (! 5) 120) (= (! 0) 1)))
  ("Fibonacci"
    (= (fib 15) 610))
  ("Modular exponentiation"
    (= (modexp 2 10 1000) 24)))

(test "Combinatorics and Probability"
  ("Permutations and combinations"
    (and (= (perm 5 2) 20) (= (comb 5 2) 10)))
  ("Basic probability"
    (approx= (probability 2 8) 0.25))
  ("Conditional probability"
    (approx= (conditional-probability 0.12 0.4) 0.3))
  ("Independent events"
    (approx= (joint-probability 0.5 0.2) 0.1))
  ("Bayes theorem"
    (approx= (bayes 0.01 0.95 0.05) 0.16101694915254236)))

;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;
;; STATISTICS
;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;

(test "Statistics"
  ("Mean median and mode"
    (and (= (mean '(1 2 3 4 5)) 3)
         (= (median '(1 2 3 4 5)) 3)
         (= (mode '(1 2 2 3 4)) 2)))
  ("Sample variance uses n minus one"
    (approx= (sample-variance '(1 2 3 4 5)) 2.5))
  ("Population variance uses n"
    (approx= (population-variance '(1 2 3 4 5)) 2.0))
  ("Sample standard deviation"
    (approx= (sample-stddev '(1 2 3 4 5)) 1.5811388300841898))
  ("Pearson correlation"
    (approx= (correlation '(1 2 3) '(2 4 6)) 1)))

;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;
;; LINEAR ALGEBRA AND COMPLEX NUMBERS
;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;

(test "Linear Algebra"
  ("Dot and cross products"
    (and (= (dot '(1 2 3) '(4 5 6)) 32)
         (equal? (cross '(1 0 0) '(0 1 0)) '(0 0 1))))
  ("Matrix multiplication"
    (equal? (matmul '((1 2) (3 4)) '((5 6) (7 8)))
            '((19 22) (43 50))))
  ("Matrix transpose"
    (equal? (transpose '((1 2 3) (4 5 6)))
            '((1 4) (2 5) (3 6))))
  ("Determinant"
    (= (det '((1 2) (3 4))) -2)))

(test "Complex Numbers"
  ("Addition"
    (= (+ 1+2i 3+4i) 4+6i))
  ("Multiplication"
    (= (* 1+2i 2+1i) 0+5i))
  ("Magnitude"
    (= (abs 3+4i) 5))
  ("Conjugate"
    (= (conj 5+7i) 5-7i)))

;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;
;; SETS AND GRAPH ALGORITHMS
;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;

(test "Set Theory"
  ("Union preserves first-seen order"
    (equal? (union '(1 2) '(2 3 4)) '(1 2 3 4)))
  ("Intersection preserves left-hand order"
    (equal? (intersection '(1 2 3) '(2 3 4)) '(2 3)))
  ("Difference"
    (equal? (difference '(1 2 3) '(2)) '(1 3)))
  ("Subset"
    (subset? '(1 2) '(1 2 3))))

(test "Graph Theory"
  ("Breadth-first traversal follows adjacency order"
    (equal? (bfs graph 'A) '(A B C D E)))
  ("Depth-first traversal follows adjacency order"
    (equal? (dfs graph 'A) '(A B D E C)))
  ("Dijkstra returns the minimum-cost path"
    (equal? (dijkstra weighted-graph 'A 'E) '(A C E))))

;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;
;; FUNCTIONAL PROGRAMMING, TYPES, RECURSION
;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;

(test "Functional Programming"
  ("Map"
    (equal? (map inc '(1 2 3)) '(2 3 4)))
  ("Fold"
    (equal? (fold (flip cons) '() '(1 2 3 4 5)) '(5 4 3 2 1)))
  ("Filter"
    (equal? (filter number? '(1 2 'a "wat" (pfffff))) '(1 2)))
  ("Reduce"
    (= (reduce + '(1 2 3 4)) 10))
  ("Composition"
    (= ((compose square inc) 4) 25))
  ("Lexically scoped currying by closures"
    (let ((add (fn (a) (fn (b) (+ a b)))))
      (= ((add 1) 2) 3))))

(test "Types and Destructuring"
  ("Primitive type predicates"
    (and (list? '(1)) (number? 72165972.451)
         (string? "Aura") (symbol? 'lmlm)
         (bool? #t) (primitive? +)))
  ("Nested list destructuring"
    (let (((a (b c) & d) '(1 (2 3) 4 5 6)))
      (and (= a 1) (= b 2) (= c 3)
           (equal? d '(4 5 6)))))
  ("Function argument destructuring"
    (let ((f (fn (a (b & c)) (list a b c))))
      (equal? '(1 2 (3)) ((f 1) '(2 3))))))

(test "Recursion"
  ("Recursive factorial"
    (= (factorial 6) 720))
  ("Tail-recursive factorial"
    (= (factorial-tail 10) 3628800))
  ("Recursive Fibonacci"
    (= (fib-rec 12) 144)))

;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;
;; LAZY SEQUENCES, PATTERN MATCHING, CONTINUATIONS
;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;

(test "Lazy Sequences"
  ("Natural numbers"
    (equal? (take 6 naturals) '(0 1 2 3 4 5)))
  ("Prime stream"
    (equal? (take 10 primes) '(2 3 5 7 11 13 17 19 23 29)))
  ("Fibonacci stream"
    (equal? (take 8 fib-stream) '(0 1 1 2 3 5 8 13))))

(test "Pattern Matching"
  ("Point pattern"
    (= (match '(point 3 4)
         ((point x y) (sqrt (+ (* x x) (* y y)))))
       5))
  ("List pattern"
    (= (match '(1 2 3) ((a b c) (+ a b c))) 6)))

(test "Continuations"
  ("Escape continuation"
    (= (call/cc (fn (exit) (exit 42) 0)) 42))
  ("Escape prevents subsequent mutation"
    (do
      (def continuation-ok #t)
      (and (= 7 (call/cc
                  (fn (escape)
                    (escape 7)
                    (set continuation-ok #f))))
           continuation-ok))))

;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;
;; RANDOMIZED PROPERTIES, EXCEPTIONS, CRYPTOGRAPHY
;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;

(test "Property Testing"
  ("Addition commutativity"
    (property 1000
      (fn ()
        (let ((a (random-int)) (b (random-int)))
          (= (+ a b) (+ b a))))))
  ("Reverse is an involution"
    (property 500
      (fn ()
        (let ((xs (random-list)))
          (equal? xs (reverse (reverse xs))))))))

(test "Exception Handling"
  ("Out-of-range list access"
    (throws? (fn () (nth '(1 2 3) 99)) IndexOutOfBounds))
  ("Invalid numeric operand"
    (throws? (fn () (+ "Aura" 5)) TypeError)))

(test "Cryptography"
  ("SHA-256 known-answer test"
    (= (sha256 "hello")
       "2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824"))
  ("Ed25519 sign and verify"
    (let ((keys (ed25519-generate)))
      (verify keys (sign keys "Aura") "Aura"))))

;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;
;; END OF MATHEMATICS & FUNCTIONAL CONFORMANCE SPECIFICATION
;;
;; Benchmarks are reports, not pass/fail tests; avoid unstable wall-clock gates.
;; P vs NP is a mathematical open problem, not a runtime boolean test.
;; AES is excluded until authenticated mode, nonce, key lifecycle, and test
;; vector contracts are specified. A round-trip alone is not security proof.
;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;
