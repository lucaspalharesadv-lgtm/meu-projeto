#!/bin/bash
# Uso: fora_br_edicao.sh EDICAO. Reconstroi tudo: alvos (hubs, tribunais, OAB, INSS, Planalto) e ultimo id .br
# a partir dos vertices, varre as arestas pegando origens FORA do .br e resolve os ids em dominios.
cd "$(dirname "$0")"; ED=$1; CA=/root/.ccr/ca-bundle.crt; B=https://data.commoncrawl.org/projects/hyperlinkgraph/$ED/domain/$ED-domain
curl -sS --cacert $CA --max-time 5400 "$B-vertices.txt.gz" | gzip -dc | awk -F'\t' '
 { r=$2; if (r ~ /^br\./) last=$1;
   if (r=="br.com.conjur"||r=="br.com.escavador"||r=="br.com.jusbrasil"||r=="br.com.jusdecisum"||r=="br.com.migalhas"||r=="br.org.oab"||r=="br.gov.planalto"||r ~ /^br\.jus\./||r ~ /^br\.org\.oab/||r=="br.gov.inss"||r=="br.gov.previdencia") print $1 > "ccidx/fb_alvos_'$ED'.txt" }
 END{print last > "ccidx/fb_last_'$ED'.txt"}'
MX=$(cat ccidx/fb_last_$ED.txt)
curl -sS --cacert $CA --max-time 7000 "$B-edges.txt.gz" | gzip -dc | awk -F'\t' -v mx="$MX" 'NR==FNR{t[$1]=1;next} ($1+0>mx)&&($2 in t){print $1"\t"$2}' ccidx/fb_alvos_$ED.txt - > ccidx/fb_edges_$ED.tsv
cut -f1 ccidx/fb_edges_$ED.tsv | sort -u > ccidx/fb_ids_$ED.txt
curl -sS --cacert $CA --max-time 5400 "$B-vertices.txt.gz" | gzip -dc | awk -F'\t' 'NR==FNR{t[$1]=1;next} ($1 in t){print $1"\t"$2}' ccidx/fb_ids_$ED.txt - > ccidx/fb_vert_$ED.tsv
echo FEITO $ED alvos=$(wc -l < ccidx/fb_alvos_$ED.txt) arestas=$(wc -l < ccidx/fb_edges_$ED.tsv) dominios=$(wc -l < ccidx/fb_vert_$ED.tsv)
