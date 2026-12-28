(test “complexity theory”

  (“P subset NP”
    (subset? P NP))

  (“SAT verification”
    (verify-sat assignment formula))

  (“P != NP unresolved”
    (unknown? ‘P!=NP)))
(define (verify-sat assignment formula)
  "Evaluates a CNF formula (list of clauses, each a list of signed literals) under an alist assignment."
  (let loop ((clauses formula))
    (cond
      ((null? clauses) #t)
      ((clause-satisfied? (car clauses) assignment) (loop (cdr clauses)))
      (else #f))))

(define (clause-satisfied? clause assignment)
  (let loop ((lits clause))
    (cond
      ((null? lits) #f)
      ((literal-true? (car lits) assignment) #t)
      (else (loop (cdr lits))))))

(define (literal-true? lit assignment)
  (let* ((negated? (and (pair? lit) (eq? (car lit) 'not)))
         (var (if negated? (cadr lit) lit))
         (entry (assq var assignment)))
    (if (not entry)
        (error 'verify-sat "Unassigned variable" var)
        (let ((val (cdr entry)))
          (if negated? (not val) (and val #t))))))

(define (subset? a b)
  (cond
    ((null? a) #t)
    ((member (car a) b) (subset? (cdr a) b))
    (else #f)))

(define (unknown? status)
  (eq? status 'unresolved))

(define (run-tests suite)
  (let ((name (car suite))
        (cases (cdr suite)))
    (let loop ((cs cases) (passed 0) (failed 0))
      (if (null? cs)
          (begin
            (display (string-append "suite=" name
                                    " passed=" (number->string passed)
                                    " failed=" (number->string failed)))
            (newline)
            (zero? failed))
          (let* ((c (car cs))
                 (label (car c))
                 (thunk (cadr c))
                 (ok (guard (exn (#t #f)) (and (thunk) #t))))
            (if ok
                (loop (cdr cs) (+ passed 1) failed)
                (begin
                  (display (string-append "FAIL: " label))
                  (newline)
                  (loop (cdr cs) passed (+ failed 1)))))))))

;; Concrete fixtures (replace with repo-provided class sets/formulas if wired into .mth.lmlm)
(define P  '(SAT-2-COLOR GCD MST SHORTEST-PATH))
(define NP '(SAT-2-COLOR GCD MST SHORTEST-PATH 3SAT CLIQUE SUBSET-SUM))
(define assignment '((x1 . #t) (x2 . #f) (x3 . #t)))
(define formula '((x1 (not x2)) ((not x1) x3) (x2 x3)))
(define P!=NP 'unresolved)

(define complexity-suite
  (list "complexity theory"
        (list "P subset NP"      (lambda () (subset? P NP)))
        (list "SAT verification" (lambda () (verify-sat assignment formula)))
        (list "P != NP unresolved" (lambda () (unknown? P!=NP)))))

(run-tests complexity-suite)
