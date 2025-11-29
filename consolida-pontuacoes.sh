#!/bin/bash

cd form || exit 1
for u in *-*; do                  
    pontos=$(cat "${u}"/*/pontuacao.csv | grep total | tail -5 | cut -d, -f2 | awk 'BEGIN{s=0;}{s+=$1}END{print s}')
    nome="${u//-/ }"
    echo "${pontos},${(C)nome}"
done > ../pontuacao-todos.csv