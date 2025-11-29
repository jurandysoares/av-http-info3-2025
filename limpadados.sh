reqs_sujas=($(find . -name 'req.txt' -exec egrep -l '^> ' '{}' \;))
resps_sujas=($(find . -name 'resp.txt' -exec egrep -l '^< ' '{}' \;))

reqs_asterisco=($(find . -name 'req.txt' -exec egrep -l '^\*' '{}' \;))

for arq in "${reqs_asterisco[@]}"; do 
    sed -i '1d' "$arq";
done

for req in "${reqs_sujas[@]}"; do
    sed -i 's/^> //;s/^>//;s/^ //' "$req";
done

for resp in "${resps_sujas[@]}"; do
    sed -i 's/^< //' "$resp";
done

for resp in "${resps_sujas[@]}"; do 
    echo; 
    echo "$resp"; 
    sed -i 's/^< //;s/^<//' "$resp"; 
done