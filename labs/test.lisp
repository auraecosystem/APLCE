(test "complexity theory"

  ("P subset NP"
    (assert (= (subset? P NP) true)))

  ("SAT verification"
    (assert (verify-sat assignment formula)))

  ("P != NP unresolved"
    (assert (= (unknown? 'P!=NP) true)))

)
