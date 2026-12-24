#!/bin/sh
# The computations behind Table 1, Question 7.1 and the check of Theorem 1.5. Needs a C compiler, python3 and nauty (geng, labelg, countg).
# Run in this folder:  sh run.sh > output.txt     It writes the lists of k-trees to the folder lists. Two processes at a time.
export LC_ALL=C
set -e
cc -O3 -o sl sl.c
cc -O3 -o grow grow.c
mkdir -p lists

echo "1. All k-trees with n vertices up to isomorphism"
trees() {
    k=$1; n=$((k + 1))
    geng -q $n $((n * k / 2)) > lists/$k.$n
    while [ $n -lt 12 ]; do
        ./grow $k < lists/$k.$n | labelg -q | sort -u > lists/$k.$((n + 1))
        n=$((n + 1))
        [ $n -lt $((k + 3)) ] && continue
        echo "k = $k, $(./sl range < lists/$k.$n)"
        countg -q --a lists/$k.$n | python3 labeled.py $k $n
    done
}
trees 2 > lists/out2 & trees 3 > lists/out3; wait
trees 4 > lists/out4; trees 5 > lists/out5; trees 6 > lists/out6
cat lists/out2 lists/out3 lists/out4 lists/out5 lists/out6

echo "2. All k-degenerate graphs with n vertices and the largest possible number of edges, kn-k(k+1)/2"
for k in 2 3 4; do
    for n in 5 6 7 8 9; do
        [ $n -le $((k + 1)) ] && continue
        e=$((k * n - k * (k + 1) / 2))
        echo "k = $k, $(geng -q $n $e:$e | ./sl degen $k)"
    done
    e=$((k * 10 - k * (k + 1) / 2))
    geng -q 10 $e:$e 0/2 | ./sl degen $k > lists/half & geng -q 10 $e:$e 1/2 | ./sl degen $k > lists/other; wait
    echo "k = $k, first half:  $(cat lists/half)"
    echo "k = $k, second half: $(cat lists/other)"
done

echo "3. All graphs with at most 9 vertices, and the connected ones with 10 (in two parts)"
for n in 1 2 3 4 5 6 7 8 9; do geng -q $n | ./sl claw; done
geng -q -c 10 0:26 | ./sl claw > lists/half & geng -q -c 10 27:45 | ./sl claw > lists/other; wait
cat lists/half lists/other
