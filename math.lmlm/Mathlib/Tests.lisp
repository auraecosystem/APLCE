(test "P versus NP"

  ("P subset NP"
    (assert (subset? P NP)))

  ("P equals NP"
    (unknown? (= P NP)))

  ("P differs from NP"
    (unknown? (!= P NP)))

)
