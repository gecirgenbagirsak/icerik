#!/usr/bin/env bash
# Is akislarinin durum kaydini main'e gonderir: kaydet.sh "<mesaj>" <dosya>...
# Arada baska bir is kayit gonderdiyse vazgecmez; guncel main'in ustune alip yeniden dener.
# Sig indirme (--depth=1) bilerek: tam gecmisi cekmek ~40 sn suruyor ve cakisma o arada oluyordu.
set -eu
mesaj="$1"; shift
for d in "$@"; do [ -e "$d" ] && git add -- "$d"; done
git diff --cached --quiet && { echo "Kaydedilecek degisiklik yok."; exit 0; }
git commit -q -m "$mesaj"
for i in 1 2 3 4 5 6; do
  if git fetch -q --depth=1 origin main; then
    if ! git rebase -q --autostash --onto FETCH_HEAD HEAD~1; then
      git rebase --abort || true
      echo "::error::Ayni dosya baska bir iste de degismis, kayit gonderilemedi."
      exit 1
    fi
    if git push -q origin HEAD:main; then echo "Kaydedildi ($i. deneme)."; exit 0; fi
  fi
  echo "Kayit gonderilemedi ($i. deneme), yeniden denenecek."
  sleep $((i * ${BEKLE:-3}))
done
echo "::error::Kayit 6 denemede gonderilemedi."
exit 1
