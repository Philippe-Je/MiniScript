// Valid test 9: left-associativity of same-precedence operators
// 10 - 3 - 2 should parse as (10 - 3) - 2 = 5  (NOT 10 - (3 - 2) = 9)
result = 10 - 3 - 2;
print result;
