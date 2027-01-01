"""TA-5: `bin/forge-fechar` (passos mecânicos de fechamento do integrador) em repositório temporário.

`gh` e `forge-check` são falsos (FORGE_GH e FORGE_CHECK); cada chamada vai para um registro, para provar o que rodou.
"""
import importlib.util
import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from ambiente_git import remoto_sem_manutencao, sem_manutencao  # noqa: E402
from apoio_forge_fechar_rapido import bash_direto, copiar_modelo  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
SCRIPT = RAIZ / "bin" / "forge-fechar"

GH_FALSO = r'''#!/usr/bin/env bash
# GH-VERSAO-MINIMA: a conferência do passo 1 lê a versão; não entra no registro (os testes leem a 1ª chamada). VERSAO_GH muda a versão.
[ "$1" = "--version" ] && { echo "gh version ${VERSAO_GH:-2.104.0} (2026-11-12)"; exit 0; }
echo "gh $*" >> "$REGISTRO"
# falha_n <arquivo>: se o arquivo guarda um número > 0, desconta um e falha (erro passageiro, como o 502 do GitHub)
falha_n() {
  local f="$ESTADO/$1" n
  [ -f "$f" ] || return 1
  n="$(cat "$f")"
  [ "$n" -gt 0 ] || return 1
  echo $((n - 1)) > "$f"
}
case "$1 $2" in
  "pr list")
    case "$*" in *"--head "*) todos="$*"; h="${todos#*--head }"; echo "${h%% *}" > "$ESTADO/branch_vista" ;; esac  # a branch da entrega, para o head padrão do pr view
    falha_n falha_lista && { echo "HTTP 502" >&2; exit 1; }
    # o head do PR aberto, como o GitHub o devolve: o arquivo "aberto_head" (só da lista), o "head" ou o da branch no remoto
    h_aberto="$(cat "$ESTADO/aberto_head" 2>/dev/null || cat "$ESTADO/head" 2>/dev/null || { r="refs/heads/$(cat "$ESTADO/branch_vista")"; git ls-remote origin "$r" | awk -v r="$r" '$2 == r {print $1}'; })"
    [ -f "$ESTADO/aberto" ] && awk -v fork="$([ -f "$ESTADO/aberto_fork" ] && echo true || echo false)" -v h="$h_aberto" '{print $1 " OPEN " $2 " " h " " fork}' "$ESTADO/aberto"
    cat "$ESTADO/lista_extra" 2>/dev/null; exit 0 ;;
  "pr view")
    # head_do_pr [arquivo]: o head que o GitHub devolve (arquivo "head" ou o da branch no remoto, que é o conferido pelo script)
    head_do_pr() { cat "$ESTADO/${1:-head}" 2>/dev/null || cat "$ESTADO/head" 2>/dev/null || { r="refs/heads/$(cat "$ESTADO/branch_vista" 2>/dev/null || echo melhoria/x)"; git ls-remote origin "$r" | awk -v r="$r" '$2 == r {print $1}'; }; }
    case "$*" in
      # FECHAR-MERGE-ESPERA-CLEAN (v049 E1.478): o estado de merge que o passo 6 espera ser CLEAN antes do merge, com o head do PR
      *"--json mergeStateStatus,headRefOid"*) echo "$(cat "$ESTADO/merge_estado" 2>/dev/null || echo CLEAN) $(head_do_pr)"; exit 0 ;;
      *"--json number --jq"*) cat "$ESTADO/numero_por_nome" 2>/dev/null || { [ -f "$ESTADO/aberto" ] && cut -d' ' -f1 "$ESTADO/aberto" || echo 7; }; exit 0 ;;
      *number,state*) [ -f "$ESTADO/aberto" ] && cat "$ESTADO/aberto"; exit 0 ;;
      *state,headRefOid,baseRefName,mergeCommit*)
        falha_n falha_estado && exit 1
        if [ -f "$ESTADO/mergeado" ] && [ -f "$ESTADO/merged_apos" ]; then
          n="$(cat "$ESTADO/merged_apos")"; echo $((n - 1)) > "$ESTADO/merged_apos"; [ "$n" -gt 1 ] || echo MERGED > "$ESTADO/estado"
        fi
        pre_base="$(cut -d' ' -f1 "$ESTADO/pre" 2>/dev/null || echo develop)"
        merge_oid="$(cat "$ESTADO/merge_commit" 2>/dev/null || echo 0123456789abcdef0123456789abcdef01234567)"
        [ -f "$ESTADO/merge_commit_vazio" ] && merge_oid=-
        echo "$(cat "$ESTADO/estado" 2>/dev/null || echo OPEN) $(head_do_pr head_final) $(cat "$ESTADO/base_final" 2>/dev/null || echo "$pre_base") $merge_oid"; exit 0 ;;
      # AUTOMATICO-ELEGIVEL (v049 E1.2694): a leitura do 3c (rascunho, fork, autor, bot e título); o arquivo "automatico" a muda (rascunho fork autor bot cita_afrouxa título), "falha_automatico" a derruba
      *title,isDraft,isCrossRepository,author*)
        [ -f "$ESTADO/falha_automatico" ] && exit 1
        # o arquivo "automatico_json" passa o --jq do script pelo jq de verdade (título de várias linhas, citação no título inteiro)
        if [ -f "$ESTADO/automatico_json" ]; then
          while [ "$1" != "--jq" ]; do shift; done; jq -r "$2" "$ESTADO/automatico_json"; exit $?
        fi
        cat "$ESTADO/automatico" 2>/dev/null || echo "false false autor false false feat: b"; exit 0 ;;
      *baseRefName,isDraft*isCrossRepository*)
        echo "$(cat "$ESTADO/pre" 2>/dev/null || echo "develop false") $(cat "$ESTADO/estado" 2>/dev/null || echo OPEN) $(head_do_pr) $(cat "$ESTADO/cross" 2>/dev/null || echo false)"; exit 0 ;;
      *baseRefName,isDraft*) echo "$(cat "$ESTADO/pre" 2>/dev/null || echo "develop false") $(cat "$ESTADO/estado" 2>/dev/null || echo OPEN)"; exit 0 ;;
      *mergeCommit*) cat "$ESTADO/merge_commit" 2>/dev/null; exit 0 ;;
      *headRefOid*) cat "$ESTADO/head" 2>/dev/null; exit 0 ;;
      *labels*|*title,body*) [ -f "$ESTADO/falha_leitura" ] && exit 1 ;;&
      *labels*)
        [ -f "$ESTADO/falha_rotulos" ] && exit 1  # só a leitura dos rótulos (RB3, v049 E1.2717), sem derrubar a do título e do corpo
        # rotulo_na_leitura N: o rótulo do dono só aparece a partir da N-ésima leitura (e a catraca passa a verde junto)
        if [ -f "$ESTADO/rotulo_na_leitura" ]; then
          n="$(( $(cat "$ESTADO/leituras_rotulo" 2>/dev/null || echo 0) + 1 ))"; echo "$n" > "$ESTADO/leituras_rotulo"
          if [ "$n" -ge "$(cat "$ESTADO/rotulo_na_leitura")" ]; then
            echo afrouxa-regra; [ -f "$ESTADO/checks_apos_rotulo" ] && cp "$ESTADO/checks_apos_rotulo" "$ESTADO/checks"; exit 0
          fi
          exit 0
        fi
        [ -f "$ESTADO/rotulos_$3" ] && { cat "$ESTADO/rotulos_$3"; exit 0; }  # os rótulos de um PR só (pr view <n>), quando a lista traz vários
        cat "$ESTADO/rotulos" 2>/dev/null; exit 0 ;;
      *title,body*) [ -f "$ESTADO/falha_corpo" ] && exit 1; cat "$ESTADO/texto" 2>/dev/null; exit 0 ;;
      *state*) falha_n falha_estado && exit 1; cat "$ESTADO/estado" 2>/dev/null || echo OPEN; exit 0 ;;
    esac ;;
  "pr create")
    # como o CI real (passo "Nada pula degrau", review A2): o par head/base passa pelo modo `degrau` da catraca, com a tabela PROMOCOES
    # e o head do servidor; recusado, o PR não nasce (no GitHub, nasceria vermelho e nunca mesclaria)
    todos="$*"; b="${todos#*--base }"; b="${b%% *}"; h="${todos#*--head }"; h="${h%% *}"
    s="$(git ls-remote origin "refs/heads/$h" | awk -v r="refs/heads/$h" '$2 == r {print $1}')"
    if ! env -u GITHUB_STEP_SUMMARY HEAD_REPO=o/r BASE_REPO=o/r python3 -I "$CATRACA_REAL" --modo degrau --ramo "$h" --base-ref "$b" --head "${s:-sem-head}" >/dev/null 2>&1; then
      echo "degrau recusado: $h -> $b" >> "$REGISTRO"; echo "pull request create failed: $h -> $b fora da tabela de promoções" >&2; exit 1
    fi
    n="$(cat "$ESTADO/numero_criado" 2>/dev/null || echo 7)"
    echo "$n develop" > "$ESTADO/aberto"
    if [ -f "$ESTADO/saida_create" ]; then cat "$ESTADO/saida_create"; else echo "https://github.com/o/r/pull/$n"; fi
    exit 0 ;;
  "pr ready") exit 0 ;;
  "pr checks")
    # como o script pede (C-6): só a leitura por JSON; cada linha do arquivo (nome, estado, tempo, link e o workflow opcional) sai como o `--jq` dele
    # a monta: nome, estado, workflow e link; sem a 5.ª coluna, o workflow é o do repositório (catraca na Catraca, o resto no CI)
    [ "${*:4}" = "--json name,bucket,link,workflow --jq .[] | [.name, .bucket, .workflow, .link] | @tsv" ] || exit 64
    checks_json() { awk -F'\t' -v OFS='\t' 'NF >= 4 {$3 = (NF >= 5) ? $5 : ($1 == "catraca" ? "Catraca" : "CI"); NF = 4} 1'; }
    if [ -f "$ESTADO/sem_checks_ate" ] && [ "$(wc -l < "$REGISTRO")" -lt "$(cat "$ESTADO/sem_checks_ate")" ]; then
      echo "no checks reported on the 'melhoria/x' branch"; exit 1
    fi
    falha_n falha_checks && { echo "HTTP 502"; exit 1; }
    checks_json < "$ESTADO/checks"; exit 0 ;;
  "pr merge")
    # FECHAR-SEM-AUTO-MERGE: o merge automático é proibido pelo dono; o falso recusa e marca, para todo teste do forge-fechar o pegar
    [[ " $* " == *" --auto "* ]] && { echo "merge automático recusado" >> "$REGISTRO"; exit 65; }
    # A5 do desenho E1.1887 (VEL-MERGE-AUTOMATICO): o --admin pula a proteção da develop; o falso recusa e marca, como o --auto
    [[ " $* " == *" --admin "* ]] && { echo "merge admin recusado" >> "$REGISTRO"; exit 65; }
    [ -f "$ESTADO/merge_502" ] && exit 1
    [ -f "$ESTADO/merge_502_mas_mescla" ] && { echo MERGED > "$ESTADO/estado"; exit 1; }
    # como o GitHub: recusa se o head do PR (arquivo "head", quando existe) não é o do --match-head-commit
    if [ -f "$ESTADO/head" ]; then
      [[ "$*" == *"--match-head-commit $(cat "$ESTADO/head")"* ]] || exit 1
    fi
    [[ "$*" == *--match-head-commit* ]] || exit 1
    # topo_apos_merge (FECHAR-CI-TOPO): a develop do servidor anda para esse sha depois do merge (outro item entrou em seguida)
    [ -f "$ESTADO/topo_apos_merge" ] && cp "$ESTADO/topo_apos_merge" "$ESTADO/develop_no_servidor"
    # merged_apos N: o merge direto deu certo, mas o GitHub só mostra o MERGED na N-ésima leitura do estado
    if [ -f "$ESTADO/merged_apos" ]; then : > "$ESTADO/mergeado"; exit 0; fi
    echo MERGED > "$ESTADO/estado"; exit 0 ;;
  "api repos/{owner}/{repo}/rules/branches/develop?per_page=100"|"api repos/{owner}/{repo}/rulesets/"*|"api repos/{owner}/{repo}/commits/"*"/check-runs?"*)
    # RB10 (v052 E900.1446): a proteção lida antes da junção automática; o --jq do script roda de verdade sobre regras.json, ruleset_<id>.json e
    # apps.json (sem o arquivo, a develop protegida e os três checks do aplicativo 15368). JSON vazio falha, como o 404. As outras leituras seguem abaixo.
    if [[ "$2" == */rulesets/* || "$*" == *".app.id"* || "$*" == *".ruleset_id"* ]]; then
      [ "$3" = --jq ] || exit 64
      tres='["bateria","bateria (python 3.14)","catraca"]'
      case "$2" in
        */rules/*) f=regras.json; padrao="$(jq -nc "$tres"' | [{type: "required_status_checks", ruleset_id: 1, parameters: {required_status_checks: map({context: ., integration_id: 15368})}}, {type: "deletion", ruleset_id: 2}]')" ;;
        */rulesets/*) f="ruleset_${2##*/}.json"; padrao='{"bypass_actors":[]}' ;;
        *) f=apps.json; padrao="$(jq -nc "$tres"' | {total_count: 3, check_runs: map({name: ., id: 900, status: "completed", conclusion: "success", app: {id: 15368}})}')" ;;
      esac
      dado="$(cat "$ESTADO/$f" 2>/dev/null || printf '%s' "$padrao")"
      [ -n "$dado" ] || { echo "HTTP 404" >&2; exit 1; }
      jq -r "$4" <<<"$dado"; exit $?
    fi ;;&
  "api repos/{owner}/{repo}/rules/branches/"*)
    # E114.5 (A3 da segurança): exigidos_<branch> traz os contextos que o ruleset da branch exige (a saída do --jq); sem ele, a branch não tem regra (`[]`)
    [[ "$2" == *"?per_page=100" ]] || exit 64
    f="${2##*/}"; cat "$ESTADO/exigidos_${f%%\?*}" 2>/dev/null
    exit 0 ;;
  "api repos/{owner}/{repo}/branches/"*"/protection/required_status_checks")
    # I2312-0264: a branch sem proteção clássica, como o GitHub responde
    echo '{"message":"Branch not protected","status":"404"}'; echo "gh: Branch not protected (HTTP 404)" >&2; exit 1 ;;
  "api repos/{owner}/{repo}/compare/"*)
    # FECHAR-CI-TOPO: só a forma que o script pede (dois sha40 e o --jq .status); a saída é compare_<base>_<head>, sem ele a leitura falha (404)
    [[ "$2" =~ ^repos/\{owner\}/\{repo\}/compare/([0-9a-f]{40})\.\.\.([0-9a-f]{40})$ ]] || exit 64
    [ "${*:3}" = "--jq .status" ] || exit 64
    cat "$ESTADO/compare_${BASH_REMATCH[1]}_${BASH_REMATCH[2]}" 2>/dev/null || exit 1
    exit 0 ;;
  "api repos/{owner}/{repo}/actions/runs?"*)
    # AT2-CATRACA-OUTRA-BASE (v049 E1.2615): as suítes das rodadas de PR provadas (a saída do --jq); `suites` (uma por linha), senão a 77. O --jq tem de
    # trazer o evento, o head, o repositório, o PR do passo 6 (pr_n, base develop) e só ci.yml ou catraca.yml: o registro guarda a chamada para os testes.
    [[ "$2" =~ ^repos/\{owner\}/\{repo\}/actions/runs\?head_sha=([0-9a-f]{40})\&event=pull_request\&per_page=100$ ]] || exit 64
    # P6 (v049 E1.4176): a rodada do ramo promocao/<versão> tem de ser pedida com a base homolog; a de qualquer outro, com a develop
    base_pr=develop; [[ "$*" != *'(.head_branch | @uri) == "promocao%2F'* ]] || base_pr=homolog
    [[ "$*" == *'.event == "pull_request"'*'.head_sha == "'"${BASH_REMATCH[1]}"'"'*'(ci|catraca)'*'.head_repository.id == .repository.id'*'.number == '*' and .base.ref == "'"$base_pr"'"'* ]] || exit 64
    falha_n falha_rodadas && { echo "HTTP 502" >&2; exit 1; }
    # rodadas.json (volta 1, A2 do QA): rodadas fictícias com o campo pull_requests[] como o GitHub o devolve (os PRs ABERTOS do head); o --jq do script
    # roda de verdade sobre elas, e o efeito do filtro (não a forma da chamada) decide as suítes. Sem o arquivo, vale o `suites` pronto.
    [ -f "$ESTADO/rodadas.json" ] && { [ "$3" = --jq ] && jq -r "$4" "$ESTADO/rodadas.json"; exit $?; }
    cat "$ESTADO/suites" 2>/dev/null || echo 77
    exit 0 ;;
  "api repos/{owner}/{repo}/commits/"*"/statuses?"*)
    # RB3 (v049 E1.2717): os statuses de um commit (statuses_<sha>.json, senão statuses.json; o --jq do script roda de verdade); sem os arquivos, os três
    # pareceres aprovados pela conta `dona`
    [[ "$2" =~ ^repos/\{owner\}/\{repo\}/commits/[0-9a-f]{40}/statuses\?per_page=100$ ]] && [ "$3" = --jq ] || exit 64
    falha_n falha_statuses && { echo "HTTP 502" >&2; exit 1; }
    sha_st="${2#*/commits/}"; st="$ESTADO/statuses_${sha_st%%/*}.json"; [ -f "$st" ] || st="$ESTADO/statuses.json"
    if [ -f "$st" ]; then jq -r "$4" "$st"; else
      printf '{"state":"success","creator":{"login":"dona"},"created_at":"2026-12-18T10:00:00Z","description":"aprovado · sha256 x"}' \
        | jq -c '[. + {context: ("parecer-review", "parecer-qa", "parecer-seguranca")}]' | jq -r "$4"
    fi
    exit $? ;;
  "api repos/{owner}/{repo}")
    [ "${*:3}" = "--jq .owner.login" ] || exit 64
    [ -f "$ESTADO/falha_dona" ] && exit 1
    cat "$ESTADO/dona" 2>/dev/null || echo dona
    exit 0 ;;
  "api repos/{owner}/{repo}/commits/"*"/pulls?"*)
    # volta 1 (A1): os PRs do sha como commits/<sha>/pulls os devolve (JSON em pulls.json, o --jq do script roda de verdade); sem o arquivo, nenhum PR (o número do PR servido pelo falso varia por teste; os casos com PRs escrevem pulls.json)
    # volta 2 (A2 do QA de c8f9e0d): como a plataforma, commits/<sha>/pulls NÃO devolve PR fechado sem merge (sonda: PR 1546, fechado, devolve 0);
    # só o aberto e o mesclado (merged_at). O script não o usa mais; o falso fica para o mutante que o troca de volta.
    [[ "$2" =~ ^repos/\{owner\}/\{repo\}/commits/[0-9a-f]{40}/pulls\?per_page=100$ ]] || exit 64
    [ "$3" = --jq ] || exit 64
    falha_n falha_pulls && { echo "HTTP 502" >&2; exit 1; }
    if [ -f "$ESTADO/pulls.json" ]; then jq 'map(select(.state == "open" or .merged_at != null))' "$ESTADO/pulls.json" | jq -r "$4"; else echo '[]' | jq -r "$4"; fi
    exit $? ;;
  "api repos/{owner}/{repo}/pulls?"*)
    # volta 2 (A1/A2): a lista por branch, como pulls?head=<dono>:<ref>&state=all a devolve: todo PR da branch, inclusive o fechado sem merge
    # (pulls.json, o --jq do script roda de verdade); sem o arquivo, nenhum PR. O head.sha de cada PR vem do arquivo.
    [[ "$2" =~ ^repos/\{owner\}/\{repo\}/pulls\?head=\{owner\}:[A-Za-z0-9._~%/-]+\&state=all\&per_page=100$ ]] || exit 64
    [ "$3" = --jq ] || exit 64
    falha_n falha_pulls && { echo "HTTP 502" >&2; exit 1; }
    if [ -f "$ESTADO/pulls.json" ]; then jq -r "$4" "$ESTADO/pulls.json"; else echo '[]' | jq -r "$4"; fi
    exit $? ;;
  "api repos/{owner}/{repo}/commits/"*)
    # FECHAR-CHECKS-ANTES-DO-MERGE: só a forma que o script pede (sha de 40 hex, os mais recentes, 100 por página, o --jq dele); a saída é a do
    # --jq (nome, id, status, conclusão): check_runs_<sha>, senão check_runs, senão os três exigidos verdes. Como o GitHub real (PR 745), o
    # filter=latest devolve uma linha por suíte: a catraca do rótulo traz a execução velha cancelled (id menor) ao lado da nova verde (E75.6)
    [[ "$2" =~ ^repos/\{owner\}/\{repo\}/commits/([0-9a-f]{40})/check-runs\?filter=latest\&per_page=100$ ]] || exit 64
    [[ "${*:3}" == '--jq .check_runs[] | [.name, .id, .status, (.conclusion // "-")'*'] | @tsv' ]] || exit 64
    # RB3 (v049 E1.2717): a partir da 2ª leitura (a do instante do merge), cada arquivo apos_checks_<nome> vira <nome> (o estado muda depois da elegibilidade)
    n="$(( $(cat "$ESTADO/leituras_check_runs" 2>/dev/null || echo 0) + 1 ))"; echo "$n" > "$ESTADO/leituras_check_runs"
    if [ "$n" -ge 2 ]; then for f in "$ESTADO"/apos_checks_*; do [ -f "$f" ] && cp "$f" "$ESTADO/${f##*apos_checks_}"; done; fi
    falha_n falha_check_runs && { echo "HTTP 502" >&2; exit 1; }
    # pre_apos_checks (E114.5, A2 da segurança): a base e o rascunho do PR mudam durante a leitura dos check-runs (vale para as leituras seguintes)
    [ -f "$ESTADO/pre_apos_checks" ] && cp "$ESTADO/pre_apos_checks" "$ESTADO/pre"
    # check_runs_pendentes N (FECHAR-SEM-AUTO-MERGE): as N primeiras leituras trazem a catraca ainda rodando; depois, as de sempre
    # a 5ª coluna é a suíte do check-run (RB2, v049 E1.2615): linha de 4 colunas dos testes antigos ganha a suíte 77, a da rodada de PR de pr_n e base develop
    suite() { awk -F'\t' 'BEGIN {OFS = "\t"} NF == 4 {$5 = 77} {print}'; }
    falha_n check_runs_pendentes && { printf 'bateria\t901\tcompleted\tsuccess\nbateria (python 3.14)\t902\tcompleted\tsuccess\ncatraca\t903\tin_progress\t-\n' | suite; exit 0; }
    set -o pipefail
    {
    cat "$ESTADO/check_runs_${BASH_REMATCH[1]}" 2>/dev/null || cat "$ESTADO/check_runs" 2>/dev/null \
      || printf 'catraca\t900\tcompleted\tcancelled\nbateria\t901\tcompleted\tsuccess\nbateria (python 3.14)\t902\tcompleted\tsuccess\ncatraca\t903\tcompleted\tsuccess\n'
    # FECHAR-READY-ANTES-DA-CATRACA (v049 E1.347): como no GitHub, o `pr ready` dispara a rodada nova da Catraca; depois dele, ela já verde
    ! grep -q '^gh pr ready' "$REGISTRO" || printf 'catraca\t9999\tcompleted\tsuccess\n'; } | suite || exit 1
    exit 0 ;;
  "run list")
    # FECHAR-ESPERA-CI-DEVELOP: só a forma que o script pede (evento push, commit e o --jq dele); a saída é a do --jq: id, status e conclusão.
    [[ "$*" =~ ^run\ list\ --branch\ [a-z]+\ --event\ push\ --commit\ ([0-9a-f]{7,64})\ --json\ databaseId,status,conclusion\ --jq\ (.*)$ ]] || exit 64
    [ "${BASH_REMATCH[2]}" = '.[] | [.databaseId, .status, .conclusion] | @tsv' ] || exit 64
    falha_n falha_runs && { echo "HTTP 502" >&2; exit 1; }
    # runs_vazias N (FECHAR-P3-SEM-EXECUCAO): as N primeiras leituras saem sem execução (lista vazia); depois, as de sempre
    falha_n runs_vazias && exit 0
    # runs_pendentes N: as N primeiras leituras saem em andamento; depois runs_<sha>, senão runs, senão uma execução verde
    falha_n runs_pendentes && { printf '1\tin_progress\t\n'; exit 0; }
    cat "$ESTADO/runs_${BASH_REMATCH[1]}" 2>/dev/null || cat "$ESTADO/runs" 2>/dev/null || printf '1\tcompleted\tsuccess\n'
    exit 0 ;;
esac
exit 64
'''
# git falso: o `push --delete` falha as primeiras N vezes (N em $ESTADO/falha_delete) e depois chama o git real; registra as
# chamadas de limpeza (worktree remove/prune, branch -D, push --delete) para provar a ordem e a ausência (o passo 7 tira a worktree pelo
# `forge-copia limpar`, nunca por `worktree remove` nem `prune`: WORKTREE-REMOVE-LIMPAR-E-FECHAR)
GIT_FALSO = r'''#!/usr/bin/env bash
if [ "$1 $2" = "push origin" ] && [ "$3" = "--delete" ]; then
  echo "git $*" >> "$REGISTRO"
  n="$(cat "$ESTADO/falha_delete" 2>/dev/null || echo 0)"
  if [ "$n" -gt 0 ]; then echo $((n - 1)) > "$ESTADO/falha_delete"; echo "HTTP 502" >&2; exit 1; fi
  # $ESTADO/delete_apaga_e_falha: o servidor apaga a ref, mas a resposta se perde (o comando sai com erro)
  if [ -f "$ESTADO/delete_apaga_e_falha" ]; then "$REAL_GIT_FALSO" "$@" >/dev/null 2>&1; exit 1; fi
fi
# $ESTADO/lsremote_develop_ok N: as N primeiras leituras da develop no servidor passam; depois falham ("vazio" em lsremote_develop_modo: sem a ref)
if [ "$1 $2 $3" = "ls-remote origin refs/heads/develop" ] && [ -f "$ESTADO/lsremote_develop_ok" ]; then
  n="$(cat "$ESTADO/lsremote_develop_ok")"
  if [ "$n" -gt 0 ]; then echo $((n - 1)) > "$ESTADO/lsremote_develop_ok"
  elif [ "$(cat "$ESTADO/lsremote_develop_modo" 2>/dev/null)" = vazio ]; then exit 0
  else echo "HTTP 502" >&2; exit 1; fi
fi
# $ESTADO/develop_no_servidor: o topo da develop que o servidor devolve (o item falso do lote o move ao "mesclar")
if [ "$1 $2 $3" = "ls-remote origin refs/heads/develop" ] && [ -f "$ESTADO/develop_no_servidor" ]; then
  printf '%s\trefs/heads/develop\n' "$(cat "$ESTADO/develop_no_servidor")"; exit 0
fi
# $ESTADO/falha_fetch (FECHAR-CRIA-BRANCH): toda busca falha, como o servidor fora do ar
[ "$1" = fetch ] && [ -f "$ESTADO/falha_fetch" ] && { echo "fatal: unable to access" >&2; exit 128; }
case "$1 $2" in
  "worktree remove"|"worktree prune"|"branch -D") echo "git $*" >> "$REGISTRO" ;;
esac
exec "$REAL_GIT_FALSO" "$@"
'''
# FECHAR-DRYRUN-PEDIDO: a leitura do pedido no --dry-run (`criterios`) acha o p1 e fica fora do registro; quem a prova é o test_fechar_dryrun_pedido
CHECK_FALSO = '#!/usr/bin/env bash\n[ "$1" != criterios ] || exit 0\necho "forge-check $*" >> "$REGISTRO"\nexit "${CHECK_RC:-0}"\n'
# FF-1: promover-homolog falso (rodado com `python3 -I`); anota os argumentos em $ESTADO/<marca> e sai com o rc dado (o padrão lê PROMOVER_RC)
PROMOVER_FALSO = """import os, sys
with open(os.path.join(os.environ["ESTADO"], "{marca}"), "a") as f: f.write(" ".join(sys.argv[1:]) + "\\n")
print(os.environ.get("PROMOVER_SAIDA", "linha do promover"))
sys.exit({rc})
"""


def promover_falso(caminho, marca, rc='int(os.environ.get("PROMOVER_RC", "0"))'):
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(PROMOVER_FALSO.format(marca=marca, rc=rc), encoding="utf-8")
    return str(caminho)


def montar_repositorio(t):
    """O repositório de partida em `t.remoto` e `t.proj`: o modelo que `copiar_modelo` monta uma vez e cada teste recebe copiado."""
    t.git("init", "-q", "--bare", str(t.remoto), cwd=t.tmp)
    remoto_sem_manutencao(t.remoto)
    t.git("clone", "-q", str(t.remoto), str(t.proj), cwd=t.tmp)
    (t.proj / "a").write_text("1\n")
    (t.proj / ".claude-plugin").mkdir()
    (t.proj / ".claude-plugin" / "plugin.json").write_text('{\n  "name": "forge"\n}\n')
    t.git("add", "a", ".claude-plugin/plugin.json")
    t.git("commit", "-q", "-m", "chore: inicio")
    t.git("branch", "-M", "develop")
    t.git("push", "-q", "origin", "develop")
    t.git("switch", "-q", "-c", "melhoria/x")
    (t.proj / "b").write_text("2\n")
    t.git("add", "b")
    t.git("commit", "-q", "-m", "feat: b")
    t.git("push", "-q", "origin", "melhoria/x")
    t.git("switch", "-q", "develop")
    # FECHAR-DRYRUN-HOMOLOG-VELHA (v048 E14.702): como num clone real, a origin/homolog local existe (o servidor daqui não a tem: a busca
    # do 1c falha e avisa); quem testa a ausência a apaga (homolog_no_servidor, sem_homolog_local).
    t.git("update-ref", "refs/remotes/origin/homolog", "develop")


class AmbienteFechar:
    """Ambiente dos testes do forge-fechar (repositório temporário, `gh`, `git` e `forge-check` falsos), sem testes: as classes de outros
    arquivos o herdam junto com `unittest.TestCase`, e a mudança aqui vale para todas (contrato explícito, não cópia de métodos)."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="fechar-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)  # cada pasta criada aqui (também a do subteste) é apagada no fim do teste
        self.estado = self.tmp / "estado"
        self.estado.mkdir()
        self.registro = self.tmp / "registro"
        self.registro.write_text("")
        for nome, texto in (("gh", GH_FALSO), ("check", CHECK_FALSO)):
            (self.tmp / nome).write_text(bash_direto(texto), encoding="utf-8")
            (self.tmp / nome).chmod(0o755)
        (self.tmp / "gitconfig").write_text("[user]\n\tname = T\n\temail = t@exemplo.test\n", encoding="utf-8")
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_") and k != "CLAUDE_PROJECT_DIR"}
        self.env.update(HOME=str(self.tmp), GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=str(self.tmp / "gitconfig"),
                        FORGE_GH=str(self.tmp / "gh"), FORGE_CHECK=str(self.tmp / "check"),
                        REGISTRO=str(self.registro), ESTADO=str(self.estado), FORGE_FECHAR_INTERVALO="0",
                        FORGE_FECHAR_TESTE="1", FORGE_FECHAR_COPIA_LIVRE="1", FORGE_FECHAR_LOG_DIR=str(self.tmp / "logs"), CATRACA_REAL=str(RAIZ / "tests" / "catraca.py"),
                        FORGE_PROMOVER=promover_falso(self.tmp / "promover.py", "promover"))
        (self.tmp / "bin").mkdir()
        (self.tmp / "bin" / "git").write_text(bash_direto(GIT_FALSO), encoding="utf-8")
        (self.tmp / "bin" / "git").chmod(0o755)
        # WORKTREE-REMOVE-LIMPAR-E-FECHAR: o `forge-copia limpar` do passo 7 relê o fim do item pelo `gh` do PATH; o falso diz MERGED e
        # anota a chamada (sem rede, R-CUSTO). Quem testa outro estado o troca.
        (self.tmp / "bin" / "gh").write_text('#!/bin/sh\necho "forge-copia gh $*" >> "$REGISTRO"\necho "MERGED false"\n', encoding="utf-8")
        (self.tmp / "bin" / "gh").chmod(0o755)
        self.env.update(REAL_GIT_FALSO=shutil.which("git"), FORGE_FECHAR_PAUSA="0", PATH=f"{self.tmp / 'bin'}:{os.environ['PATH']}")
        self.env = sem_manutencao(self.env)
        self.remoto, self.proj = self.tmp / "remoto.git", self.tmp / "proj"
        copiar_modelo("fechar", self, montar_repositorio)
        (self.estado / "checks").write_text("bateria\tpass\t1m\turl\nbateria (python 3.14)\tpass\t1m\turl\ncatraca\tpass\t5s\turl\n")

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def git(self, *args, cwd=None):
        r = subprocess.run(["git", *args], cwd=cwd or self.proj, env=self.env, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.strip()

    def chamadas(self):
        return self.registro.read_text().splitlines()

    def destino_do_forge(self, env, arvore=None):
        """Fora do modo de teste (E1.3699, E1.3715): o origin passa a ser o repositório do manifesto (de brinquedo, na `arvore` do script;
        sem ela, o do Forge), e o ssh falso o serve da pasta de brinquedo, sem rede. Tudo pelo ambiente, que é a config do usuário."""
        if arvore:
            (arvore / ".claude-plugin").mkdir(exist_ok=True)
            (arvore / ".claude-plugin" / "plugin.json").write_text('{\n  "name": "forge",\n  "repository": "https://x.invalid/dono/repo"\n}\n',
                                                                  encoding="utf-8")
        manifesto = json.loads(((arvore or RAIZ) / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        host, caminho = manifesto["repository"].removeprefix("https://").split("/", 1)
        ssh = self.tmp / "ssh"
        ssh.write_text(f'#!/bin/sh\nfor c; do :; done  # o último argumento: git-<serviço> <caminho>\nexec git "$(expr "$c" : "git-\\([a-z-]*\\)")" "{self.remoto}"\n',
                       encoding="utf-8")
        ssh.chmod(0o755)
        n = int(env.get("GIT_CONFIG_COUNT", "0"))
        env.update({"GIT_CONFIG_COUNT": str(n + 1), f"GIT_CONFIG_KEY_{n}": f"url.git@{host}:{caminho}.insteadOf",
                    f"GIT_CONFIG_VALUE_{n}": str(self.remoto), "GIT_SSH_COMMAND": shlex.quote(str(ssh)), "GIT_SSH_VARIANT": "ssh"})

    def sem_homolog_local(self):
        """O clone que nunca buscou a homolog: apaga a origin/homolog que o setUp criou."""
        self.git("update-ref", "-d", "refs/remotes/origin/homolog")


class Fechar(AmbienteFechar, unittest.TestCase):
    def fechar(self, *args, **extra):
        env = dict(self.env, **extra)
        return subprocess.run(["bash", str(SCRIPT), *args], cwd=self.proj, env=env, capture_output=True, text=True,
                              timeout=60)

    def estado_do_repo(self):
        return (self.git("branch", "-a"), self.git("rev-parse", "develop"), self.git("ls-remote", "origin"))

    def test_fluxo_completo_mescla_com_squash_e_limpa(self):
        sha = self.git("rev-parse", "melhoria/x")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        chamadas = self.chamadas()
        self.assertEqual(chamadas[0], "forge-check pr p1 --ref refs/heads/melhoria/x --base origin/develop")  # B5: o parecer é conferido no sha
        self.assertTrue(any(c.startswith("gh pr create --base develop --head melhoria/x") for c in chamadas))
        self.assertIn(f"gh pr merge melhoria/x --merge --match-head-commit {sha}", chamadas)
        self.assertNotIn("melhoria/x", self.git("ls-remote", "origin", "refs/heads/melhoria/x"))
        self.assertEqual(self.git("branch", "--list", "melhoria/x"), "")
        corpo = self.registro.read_text()
        self.assertIn("## Projeto de origem\nForge", corpo)
        self.assertIn("## Como medir\nVer", corpo)

    def test_1c_promovivel_segue_com_o_sha_conferido(self):
        sha = self.git("rev-parse", "melhoria/x")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn("[1c]", r.stdout)
        self.assertEqual((self.estado / "promover").read_text(), f"--conferir-ref {sha}\n")

    def assert_parou_no_1c(self, r):
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("parou no passo 1c", r.stderr)
        self.assertFalse([c for c in self.chamadas() if c.startswith(("gh pr create", "gh pr ready", "gh pr merge"))])

    def test_1c_rc_diferente_de_0_ou_prazo_para_sem_pr_nem_merge(self):
        for rc in ("1", "2", "124"):
            with self.subTest(rc=rc):
                r = self.fechar("p1", "--ref", "melhoria/x", PROMOVER_RC=rc, PROMOVER_SAIDA="docs/qa/x.md: parecer reprovado")
                self.assert_parou_no_1c(r)
                self.assertIn(f"(rc {rc};", r.stderr)
                self.assertIn("docs/qa/x.md: parecer reprovado", r.stderr)

    def test_1c_release_nao_promovida_para_e_manda_promover(self):
        r = self.fechar("p1", "--ref", "melhoria/x", PROMOVER_RC="1",
                        PROMOVER_SAIDA="forge-check pr release-9.9.9 contra a main: parecer desatualizado ou faltando")
        self.assert_parou_no_1c(r)
        self.assertIn("release-9.9.9 contra a main", r.stderr)
        self.assertIn("com release na develop ainda não promovida, promova-a (scripts/promover-homolog.py) antes de mesclar "
                      "outra branch (R-FLUXO)", r.stderr)

    def test_1c_script_ausente_para(self):
        r = self.fechar("p1", "--ref", "melhoria/x", FORGE_PROMOVER=str(self.tmp / "nao-existe.py"))
        self.assert_parou_no_1c(r)
        self.assertIn("não achei", r.stderr)

    def fabrica_copiada(self):
        """bin/forge-fechar copiado para outra pasta, com o promover dela (rc 1); o scripts/ do cwd (a branch) traz um que passa."""
        fab = self.tmp / "fab"
        (fab / "bin").mkdir(parents=True)
        shutil.copy(SCRIPT, fab / "bin" / "forge-fechar")
        promover_falso(fab / "scripts" / "promover-homolog.py", "da_fabrica", rc=1)
        promover_falso(self.proj / "scripts" / "promover-homolog.py", "do_cwd", rc=0)
        return fab / "bin" / "forge-fechar"

    def test_1c_usa_o_script_do_diretorio_do_fechar_e_nao_o_do_cwd(self):
        env = {k: v for k, v in self.env.items() if k != "FORGE_PROMOVER"}
        r = subprocess.run(["bash", str(self.fabrica_copiada()), "p1", "--ref", "melhoria/x"], cwd=self.proj, env=env,
                           capture_output=True, text=True, timeout=60)
        self.assert_parou_no_1c(r)
        self.assertTrue((self.estado / "da_fabrica").exists())
        self.assertFalse((self.estado / "do_cwd").exists())

    def test_1c_forge_promover_sem_o_modo_de_teste_e_ignorado_com_aviso(self):
        caminho = self.tmp / "caminho"
        caminho.mkdir()
        (caminho / "forge-check").symlink_to(self.tmp / "check")
        (caminho / "gh").symlink_to(self.tmp / "gh")
        env = {k: v for k, v in self.env.items() if k not in ("FORGE_FECHAR_TESTE", "FORGE_CHECK", "FORGE_GH",
                                                              "FORGE_FECHAR_INTERVALO", "FORGE_FECHAR_PAUSA")}
        env.update(PATH=f"{caminho}:{env['PATH']}", FORGE_PROMOVER=promover_falso(self.tmp / "falso.py", "falso", rc=0))
        # FECHAR-NUNCA-AUTO: fora do modo de teste a cópia tem de ser a da origin/develop; o servidor recebe este bin/forge-fechar e,
        # pela FECHAR-RODA-A-COPIA-CONFERIDA (v048 E14.510), o promover da fábrica, que só roda se igual ao da develop conferida
        fabrica = self.fabrica_copiada()
        do_cwd = (self.proj / "scripts" / "promover-homolog.py").read_bytes()
        (self.proj / "scripts" / "promover-homolog.py").write_bytes((fabrica.parent.parent / "scripts" / "promover-homolog.py").read_bytes())
        (self.proj / "bin").mkdir()
        shutil.copy(SCRIPT, self.proj / "bin" / "forge-fechar")
        self.git("add", "bin/forge-fechar", "scripts/promover-homolog.py")
        self.git("commit", "-q", "-m", "chore: fechar")
        self.git("push", "-q", "origin", "develop")
        (self.proj / "scripts" / "promover-homolog.py").write_bytes(do_cwd)
        self.destino_do_forge(env, fabrica.parent.parent)
        r = subprocess.run(["bash", str(fabrica), "p1", "--ref", "melhoria/x"], cwd=self.proj, env=env,
                           capture_output=True, text=True, timeout=60)
        self.assertIn("FORGE_PROMOVER só valem com FORGE_FECHAR_TESTE=1", r.stderr)
        self.assert_parou_no_1c(r)
        self.assertTrue((self.estado / "da_fabrica").exists())
        self.assertFalse((self.estado / "falso").exists())

    def test_1c_fora_da_base_develop_nao_roda(self):
        self.assertNotEqual(self.fechar("p1", "--ref", "melhoria/x", "--base", "origin/homolog").returncode, 0)
        self.assertFalse((self.estado / "promover").exists())

    # ---- FECHAR-DRY-RUN-1C (v0478): o --dry-run roda o --conferir-ref de verdade, sem buscar a homolog ----
    def test_1c_no_dry_run_roda_o_conferir_ref_contra_a_homolog_local_sem_busca(self):
        sha = self.git("rev-parse", "melhoria/x")
        self.git("push", "-q", "origin", "melhoria/x:refs/heads/homolog")
        local = self.git("rev-parse", "develop")
        self.git("update-ref", "refs/remotes/origin/homolog", local)
        r = self.fechar("p1", "--ref", "melhoria/x", "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn(f"[1c] python3 -I {self.tmp / 'promover.py'} --conferir-ref {sha}", r.stdout)
        self.assertEqual((self.estado / "promover").read_text(), f"--conferir-ref {sha}\n")
        self.assertIn(f"1c: promovível (contra a origin/homolog local {local[:12]}, sem busca).", r.stdout)
        self.assertEqual(self.homolog_local(), local)  # o --dry-run não fala com o servidor
        self.assertIn("[7]", r.stdout)
        self.assertFalse([c for c in self.chamadas() if c.startswith(("gh ", "forge-check "))])

    def test_1c_no_dry_run_que_recusa_para_com_1_e_diz_a_homolog_lida(self):
        local = self.git("rev-parse", "develop")
        self.git("update-ref", "refs/remotes/origin/homolog", local)
        r = self.fechar("p1", "--ref", "melhoria/x", "--dry-run", PROMOVER_RC="1", PROMOVER_SAIDA="versão 0.47.6 já na homolog")
        self.assert_parou_no_1c(r)
        self.assertIn("versão 0.47.6 já na homolog", r.stderr)
        self.assertIn(f"--dry-run: conferido contra a origin/homolog local ({local[:12]}), sem busca; se ela estiver velha, rode git fetch "
                      "origin homolog e repita", r.stderr)
        self.assertNotIn("[2] ", r.stdout)
        self.assertTrue(self.log_de(r).read_text().splitlines()[-1].endswith(" fim: código 1"))

    # FECHAR-DRYRUN-HOMOLOG-VELHA (v048 E14.702): sem a origin/homolog local, para antes do --conferir-ref, com o fetch que resolve
    def test_1c_no_dry_run_sem_origin_homolog_para_com_mensagem_clara_sem_rodar_o_promover(self):
        self.sem_homolog_local()
        r = self.fechar("p1", "--ref", "melhoria/x", "--dry-run")
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("parou no passo 1c do --dry-run: sem a origin/homolog neste clone, o 1c não roda (o --dry-run não busca no "
                      "servidor); rode git fetch origin homolog e repita (nada foi aberto nem mesclado)", r.stderr)
        self.assertFalse((self.estado / "promover").exists())
        self.assertNotIn("1c: promovível", r.stdout)
        self.assertNotIn("[2] ", r.stdout)

    # FECHAR-DRYRUN-SEM-BRANCH (v0481 E14.32): o 1c que não roda nunca sai com 0
    def test_1c_no_dry_run_sem_a_branch_local_cria_da_origin_sem_rastreio_e_roda(self):
        sha = self.git("rev-parse", "melhoria/x")
        self.git("branch", "-q", "-D", "melhoria/x")
        r = self.fechar("p1", "--ref", "melhoria/x", "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn(f"registro: criei a branch local melhoria/x na origin/melhoria/x ({sha[:12]}, sem rastreio); ela sai no fim "
                      "do --dry-run e o passo real lê o servidor (para conferir um head mais novo, git fetch origin melhoria/x e repita)",
                      r.stdout)
        self.assertIn("sem a branch local, ela nasce da origin/melhoria/x só para o 1c e sai no fim", r.stdout)
        rastreio = subprocess.run(["git", "config", "--get", "branch.melhoria/x.merge"], cwd=self.proj, env=self.env, capture_output=True)
        self.assertEqual(rastreio.returncode, 1, rastreio.stdout)  # sem rastreio: a chave não existe
        self.assertEqual((self.estado / "promover").read_text(), f"--conferir-ref {sha}\n")
        self.assertIn("pr p1 --ref refs/heads/melhoria/x --base", r.stdout)
        self.assertNotIn("não rodou", r.stdout)
        self.assertEqual(self.git("branch", "--list", "melhoria/x"), "")  # a ref do 1c sai no fim()
        self.assertIn("registro: apaguei a branch local melhoria/x", r.stderr)

    def test_dry_run_sem_a_branch_local_nao_prende_o_passo_real_na_origin_velha(self):
        velho = self.git("rev-parse", "melhoria/x")
        novo = self.git("commit-tree", "melhoria/x^{tree}", "-p", velho, "-m", "feat: outro agente")
        self.git("push", "-q", "origin", f"{novo}:refs/heads/melhoria/x")  # o servidor anda
        self.git("update-ref", "refs/remotes/origin/melhoria/x", velho)  # a origin/<b> deste clone fica velha
        self.git("branch", "-q", "-D", "melhoria/x")
        seco = self.fechar("p1", "--ref", "melhoria/x", "--dry-run")
        self.assertEqual(seco.returncode, 0, seco.stderr + seco.stdout)
        self.assertEqual((self.estado / "promover").read_text(), f"--conferir-ref {velho}\n")
        self.assertEqual(self.git("branch", "--list", "melhoria/x"), "")
        real = self.fechar("p1", "--ref", "melhoria/x")
        self.assertIn(real.returncode, (0, 3), real.stderr + real.stdout)
        self.assertNotIn("envie a branch", real.stderr)
        self.assertIn(f"forge-check pr p1 --ref {novo} --base origin/develop", self.chamadas())

    def test_1c_no_dry_run_sem_a_branch_local_que_recusa_para_com_1(self):
        self.git("branch", "-q", "-D", "melhoria/x")
        self.assert_parou_no_1c(self.fechar("p1", "--ref", "melhoria/x", "--dry-run", PROMOVER_RC="1"))
        self.assertEqual(self.git("branch", "--list", "melhoria/x"), "")  # a recusa também apaga a ref criada

    def test_1c_no_dry_run_sem_a_branch_local_nem_a_origin_para_com_1_e_diz_como_destravar(self):
        self.git("branch", "-q", "-D", "melhoria/x")
        self.git("update-ref", "-d", "refs/remotes/origin/melhoria/x")
        r = self.fechar("p1", "--ref", "melhoria/x", "--dry-run")
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("parou no --dry-run: sem a branch local melhoria/x e sem a origin/melhoria/x neste clone, o 1c não roda "
                      "(o --dry-run não busca no servidor); rode git fetch origin melhoria/x e repita", r.stderr)
        self.assertFalse((self.estado / "promover").exists())
        self.assertNotIn("[1c]", r.stdout)
        self.assertEqual(self.git("branch", "--list", "melhoria/x"), "")
        self.assertTrue(self.log_de(r).read_text().splitlines()[-1].endswith(" fim: código 1"))

    def test_1c_no_dry_run_que_nao_cria_a_branch_para_com_1(self):
        self.git("branch", "-q", "-D", "melhoria/x")
        (self.proj / ".git" / "refs" / "heads" / "melhoria").mkdir(parents=True, exist_ok=True)
        (self.proj / ".git" / "refs" / "heads" / "melhoria" / "x.lock").write_text("")  # a ref travada: git branch falha
        r = self.fechar("p1", "--ref", "melhoria/x", "--dry-run")
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("parou no --dry-run: não consegui criar a branch local melhoria/x na origin/melhoria/x", r.stderr)
        self.assertFalse((self.estado / "promover").exists())

    def test_limpar_dry_run_sem_a_branch_so_descreve_o_passo_7(self):
        self.git("branch", "-q", "-D", "melhoria/x")
        self.git("update-ref", "-d", "refs/remotes/origin/melhoria/x")
        r = self.fechar("p1", "--ref", "melhoria/x", "--limpar", "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn("[7] com prova de PR MERGED em develop", r.stdout)
        self.assertNotIn("[1c]", r.stdout)
        self.assertFalse((self.estado / "promover").exists())
        self.assertEqual(self.chamadas(), [])

    # ---- FECHAR-SEM-HOMOLOG-LOCAL ----
    def homolog_no_servidor(self, rev):
        """A homolog no servidor em <rev>, e a origin/homolog deste clone apagada (o clone que nunca a buscou)."""
        self.git("push", "-q", "origin", f"{rev}:refs/heads/homolog")
        self.git("update-ref", "-d", "refs/remotes/origin/homolog")
        return self.git("rev-parse", rev)

    def homolog_local(self):
        return subprocess.run(["git", "rev-parse", "-q", "--verify", "refs/remotes/origin/homolog"], cwd=self.proj, env=self.env,
                              capture_output=True, text=True).stdout.strip()

    def test_1c_sem_origin_homolog_no_clone_busca_so_ela_antes_do_promover(self):
        sha_h = self.homolog_no_servidor("develop")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(self.homolog_local(), sha_h)
        self.assertNotIn("aviso: sem origin/homolog", r.stderr)

    def test_1c_com_origin_homolog_velha_no_clone_busca_a_do_servidor_antes_do_promover(self):
        # FECHAR-HOMOLOG-FRESCA (v0478): a local velha recusava por versão antiga (0.47.6 contra a 0.47.7 do servidor); o promover lê a nova
        velho = self.homolog_no_servidor("develop")
        self.git("push", "-q", "origin", "melhoria/x:refs/heads/homolog")
        novo = self.git("rev-parse", "melhoria/x")
        self.git("update-ref", "refs/remotes/origin/homolog", velho)
        visto = self.tmp / "homolog_vista"
        (self.tmp / "promover.py").write_text(
            "import subprocess, sys\n"
            "h = subprocess.run(['git', 'rev-parse', 'refs/remotes/origin/homolog'], capture_output=True, text=True).stdout.strip()\n"
            f"open({str(visto)!r}, 'w').write(h)\nsys.exit(0)\n", encoding="utf-8")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(visto.read_text(), novo)
        self.assertEqual(self.homolog_local(), novo)
        self.assertNotIn("aviso:", r.stderr)

    def test_1c_busca_que_falha_com_a_homolog_local_avisa_que_ela_pode_estar_velha(self):
        local = self.git("rev-parse", "develop")
        self.git("update-ref", "refs/remotes/origin/homolog", local)  # o servidor do setUp não tem homolog: a busca falha
        r = self.fechar("p1", "--ref", "melhoria/x", PROMOVER_RC="1")
        self.assert_parou_no_1c(r)
        self.assertIn(f"aviso: a busca da origin/homolog falhou (git fetch origin homolog); o promover-homolog decide com a local "
                      f"({local[:12]}), que pode estar velha.", r.stderr)
        self.assertNotIn("aviso: sem origin/homolog neste clone e a busca falhou (git fetch", r.stderr)
        self.assertEqual(self.homolog_local(), local)

    def test_1c_busca_da_homolog_que_falha_avisa_e_o_promover_decide(self):
        self.sem_homolog_local()
        for rc in ("1", "0"):  # o 1 primeiro: o 0 mescla e limpa a branch
            with self.subTest(rc=rc):
                self.registro.write_text("")
                r = self.fechar("p1", "--ref", "melhoria/x", PROMOVER_RC=rc)  # o servidor do setUp não tem homolog
                self.assertIn("aviso: sem origin/homolog neste clone e a busca falhou (git fetch origin homolog); o promover-homolog decide.", r.stderr)  # a do 1c, não a do passo 1
                self.assertEqual(self.homolog_local(), "")
                if rc == "1":
                    self.assert_parou_no_1c(r)
                else:
                    self.assertEqual(r.returncode, 0, r.stderr + r.stdout)

    def remota_apagada_depois_do_merge(self, lista_extra):
        sha = self.git("rev-parse", "melhoria/x")
        (self.estado / "lista_extra").write_text(lista_extra.format(sha=sha))
        self.git("push", "-q", "origin", "--delete", "melhoria/x")  # o GitHub apaga a branch depois do merge
        return sha

    def test_2_remota_apagada_com_pr_merged_no_head_nao_pede_push_e_limpa(self):
        self.remota_apagada_depois_do_merge("234 MERGED develop {sha} false\n")
        (self.estado / "estado").write_text("MERGED")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn("não peço push", r.stdout)
        self.assertNotIn("git push origin melhoria/x", r.stderr)
        self.assertEqual(self.criacoes(), [])
        self.assertEqual(self.merges(), [])
        self.assertEqual(self.git("branch", "--list", "melhoria/x"), "")

    def test_2_remota_apagada_com_o_head_ja_na_base_nao_pede_push(self):
        self.git("merge", "-q", "--no-ff", "melhoria/x", "-m", "merge x")
        self.git("push", "-q", "origin", "develop")
        self.remota_apagada_depois_do_merge("")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn("não peço push", r.stdout)
        self.assertEqual(self.criacoes(), [])
        self.assertEqual(self.git("branch", "--list", "melhoria/x"), "")

    def test_2_remota_apagada_sem_merge_do_head_no_alvo_continua_pedindo_push(self):
        casos = {"sem PR": "", "PR aberto": "234 OPEN develop {sha} false\n", "PR de fork": "234 MERGED develop {sha} true\n",
                 "outra base": "234 MERGED homolog {sha} false\n", "outro head": "234 MERGED develop " + "0" * 40 + " false\n"}
        for nome, lista in casos.items():
            with self.subTest(caso=nome):
                self.registro.write_text("")
                self.git("push", "-q", "origin", "melhoria/x")
                self.remota_apagada_depois_do_merge(lista)
                r = self.fechar("p1", "--ref", "melhoria/x")
                self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
                self.assertIn("parou no passo 2: melhoria/x não está no origin (git push origin melhoria/x", r.stderr)
                self.assertEqual(self.merges(), [])

    def test_2_remota_com_outro_head_e_o_conferido_mesclado_continua_parando(self):
        sha = self.git("rev-parse", "melhoria/x")
        (self.estado / "lista_extra").write_text(f"234 MERGED develop {sha} false\n")
        self.git("switch", "-q", "melhoria/x")
        (self.proj / "c").write_text("3\n")
        self.git("add", "c")
        self.git("commit", "-q", "-m", "feat: c")
        self.git("push", "-q", "origin", "melhoria/x")
        self.git("reset", "-q", "--hard", sha)  # o clone ficou no head mesclado; o servidor tem um commit além dele
        self.git("switch", "-q", "develop")
        self.git("worktree", "add", "-q", str(self.tmp / "wt-x"), "melhoria/x")  # usada por uma árvore: não avança (FECHAR-LOCAL-ATRAS-AVANCA)
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("parou no passo 2: o head local", r.stderr)
        self.assertNotEqual(self.git("ls-remote", "origin", "refs/heads/melhoria/x"), "")

    def test_dry_run_nao_altera_nada_nem_chama_gh_ou_check(self):
        antes = self.estado_do_repo()
        r = self.fechar("p1", "--ref", "melhoria/x", "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr)
        for n in "1234567":
            self.assertIn(f"[{n}]", r.stdout)
        self.assertEqual(self.chamadas(), [])
        self.assertEqual(self.estado_do_repo(), antes)

    def test_para_no_primeiro_erro_forge_check(self):
        r = self.fechar("p1", "--ref", "melhoria/x", CHECK_RC="1")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("passo 1", r.stderr)
        self.assertEqual(self.chamadas(), ["forge-check pr p1 --ref refs/heads/melhoria/x --base origin/develop"])

    def test_para_se_head_remoto_difere_do_local(self):
        self.git("switch", "-q", "melhoria/x")
        (self.proj / "c").write_text("3\n")
        self.git("add", "c")
        self.git("commit", "-q", "-m", "feat: c")
        self.git("switch", "-q", "develop")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("passo 2", r.stderr)
        self.assertFalse(any(c.startswith("gh ") for c in self.chamadas()))

    def test_recusa_base_main_e_base_fora_do_fluxo(self):
        for base in ("origin/main", "main", "origin/outra"):
            r = self.fechar("p1", "--ref", "melhoria/x", "--base", base)
            self.assertNotEqual(r.returncode, 0, base)
        self.assertIn("main", self.fechar("p1", "--ref", "melhoria/x", "--base", "origin/main", "--dry-run").stderr)
        self.assertEqual(self.chamadas(), [])

    def test_recusa_check_vermelho_e_nao_mescla(self):
        (self.estado / "checks").write_text("bateria\tfail\t1m\turl\n")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("passo 4", r.stderr)
        self.assertFalse(any("pr merge" in c for c in self.chamadas()))

    def test_check_pendente_ate_o_limite_nao_mescla(self):
        (self.estado / "checks").write_text("bateria\tpending\t0\turl\n")
        r = self.fechar("p1", "--ref", "melhoria/x", "--espera", "0")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("pendentes", r.stderr)
        self.assertFalse(any("pr merge" in c for c in self.chamadas()))

    ITEM_MARCADO = "feat: x\n## Checklist\n- [x] Rótulo `afrouxa-regra` pedido ao dono (afrouxa regra, motivo no corpo)\n"

    def test_recusa_quando_item_do_rotulo_marcado_e_rotulo_nao_aplicado(self):
        (self.estado / "texto").write_text(self.ITEM_MARCADO)
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("passo 5", r.stderr)
        chamadas = self.chamadas()
        self.assertFalse(any("pr merge" in c or "pr edit" in c or "--add-label" in c for c in chamadas))

    def test_mensagem_do_passo_5_diz_que_o_gatilho_foi_o_titulo(self):
        (self.estado / "texto").write_text("feat: x (afrouxa-regra)\nCorpo.\n")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertIn("pedido pelo título", r.stderr)
        self.assertNotIn("item marcado do corpo", r.stderr)
        self.assertIn("--esperar-rotulo", r.stderr)

    def test_mensagem_do_passo_5_diz_que_o_gatilho_foi_o_item_do_corpo(self):
        (self.estado / "texto").write_text(self.ITEM_MARCADO)
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertIn("pedido por um item marcado do corpo", r.stderr)
        self.assertNotIn("pedido pelo título", r.stderr)

    def test_prazo_esgotado_com_esperar_rotulo_para_sem_mandar_repetir_a_opcao(self):
        (self.estado / "texto").write_text(self.ITEM_MARCADO)
        r = self.fechar("p1", "--ref", "melhoria/x", "--esperar-rotulo", "--espera", "0")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("pedido por um item marcado do corpo", r.stderr)
        self.assertNotIn("rode de novo com --esperar-rotulo", r.stderr)
        self.assertFalse(any("pr merge" in c for c in self.chamadas()))

    def test_corpo_que_so_cita_o_nome_do_rotulo_nao_para(self):
        (self.estado / "texto").write_text(
            "feat: x\nO #222 só o dono aplica o rótulo afrouxa-regra.\n"
            "- [ ] Rótulo afrouxa-regra pedido ao dono\n- [x] Testes verdes\n")
        self.assertEqual(self.fechar("p1", "--ref", "melhoria/x").returncode, 0)

    def test_titulo_que_cita_o_rotulo_sem_o_rotulo_aplicado_para(self):
        (self.estado / "texto").write_text("feat: x (afrouxa-regra)\nCorpo sem item marcado.\n")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("passo 5", r.stderr)
        self.assertFalse(any("pr merge" in c for c in self.chamadas()))

    def test_titulo_que_cita_o_rotulo_com_o_rotulo_aplicado_segue(self):
        (self.estado / "texto").write_text("feat: x (afrouxa-regra)\nCorpo.\n")
        (self.estado / "rotulos").write_text("afrouxa-regra\n")
        self.assertEqual(self.fechar("p1", "--ref", "melhoria/x").returncode, 0)

    def test_item_marcado_com_mais_ou_lista_numerada_tambem_para(self):
        for item in ("+ [x] pede o rótulo afrouxa-regra", "1. [x] pede o rótulo afrouxa-regra",
                     "12) [X] pede o rótulo afrouxa-regra"):
            with self.subTest(item=item):
                (self.estado / "texto").write_text(f"feat: x\n{item}\n")
                r = self.fechar("p1", "--ref", "melhoria/x")
                self.assertNotEqual(r.returncode, 0)
                self.assertIn("passo 5", r.stderr)

    def test_corpo_gerado_traz_o_item_do_rotulo_desmarcado(self):
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr)
        criacao = self.registro.read_text()  # o corpo tem várias linhas; o registro guarda o argumento inteiro
        self.assertIn("- [ ] ", criacao)
        self.assertIn("afrouxa-regra", criacao)
        self.assertNotIn("[x]", criacao.lower())

    def test_rotulo_pedido_e_aplicado_pelo_dono_segue(self):
        (self.estado / "texto").write_text(self.ITEM_MARCADO)
        (self.estado / "rotulos").write_text("afrouxa-regra\n")
        self.assertEqual(self.fechar("p1", "--ref", "melhoria/x").returncode, 0)

    def test_item_marcado_com_x_maiusculo_e_marcador_asterisco_tambem_para(self):
        (self.estado / "texto").write_text("feat: x\n  * [X] pede o rótulo afrouxa-regra\n")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("passo 5", r.stderr)

    def _espera_rotulo(self, leitura, catraca_vermelha=False):
        (self.estado / "texto").write_text(self.ITEM_MARCADO)
        (self.estado / "rotulo_na_leitura").write_text(f"{leitura}\n")
        if catraca_vermelha:
            (self.estado / "checks").write_text("bateria\tpass\t1m\turl\ncatraca\tfail\t5s\turl\n")
            (self.estado / "checks_apos_rotulo").write_text("bateria\tpass\t1m\turl\nbateria (python 3.14)\tpass\t1m\turl\ncatraca\tpass\t5s\turl\n")

    def test_esperar_rotulo_mescla_quando_o_rotulo_aparece_na_leitura_n(self):
        self._espera_rotulo(4, catraca_vermelha=True)
        sha = self.git("rev-parse", "melhoria/x")
        (self.estado / "head").write_text(sha)
        r = self.fechar("p1", "--ref", "melhoria/x", "--esperar-rotulo", "--espera", "60")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        chamadas = self.chamadas()
        self.assertGreaterEqual(int((self.estado / "leituras_rotulo").read_text()), 4)
        self.assertTrue(any(f"--match-head-commit {sha}" in c for c in chamadas if "pr merge" in c))
        self.assertFalse(any("--add-label" in c or "pr edit" in c for c in chamadas))

    def test_esperar_rotulo_prazo_esgotado_para_como_sem_a_opcao(self):
        (self.estado / "texto").write_text(self.ITEM_MARCADO)
        r = self.fechar("p1", "--ref", "melhoria/x", "--esperar-rotulo", "--espera", "0")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("passo 5", r.stderr)
        self.assertIn("o dono ainda não o aplicou", r.stderr)
        self.assertFalse(any("pr merge" in c for c in self.chamadas()))

    def test_esperar_rotulo_prazo_esgotado_com_catraca_vermelha_nao_mescla(self):
        (self.estado / "checks").write_text("bateria\tpass\t1m\turl\ncatraca\tfail\t5s\turl\n")
        (self.estado / "texto").write_text(self.ITEM_MARCADO)
        r = self.fechar("p1", "--ref", "melhoria/x", "--esperar-rotulo", "--espera", "0")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("o dono ainda não o aplicou", r.stderr)
        self.assertFalse(any("pr merge" in c for c in self.chamadas()))

    def test_esperar_rotulo_head_que_muda_durante_a_espera_para(self):
        self._espera_rotulo(50)
        (self.estado / "head").write_text("0" * 40)
        r = self.fechar("p1", "--ref", "melhoria/x", "--esperar-rotulo", "--espera", "60")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("head", r.stderr)
        self.assertFalse(any("pr merge" in c for c in self.chamadas()))

    def test_esperar_rotulo_outro_check_vermelho_para_sem_esperar(self):
        (self.estado / "checks").write_text("bateria\tfail\t1m\turl\n")
        (self.estado / "texto").write_text(self.ITEM_MARCADO)
        r = self.fechar("p1", "--ref", "melhoria/x", "--esperar-rotulo", "--espera", "60")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("passo 4", r.stderr)
        self.assertFalse(any("pr merge" in c for c in self.chamadas()))

    def test_esperar_rotulo_catraca_vermelha_com_rotulo_aplicado_para_apos_a_tolerancia(self):
        (self.estado / "checks").write_text("catraca\tfail\t5s\turl\n")
        (self.estado / "rotulos").write_text("afrouxa-regra\n")
        r = self.fechar("p1", "--ref", "melhoria/x", "--esperar-rotulo", "--espera", "600")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("passo 4", r.stderr)
        self.assertFalse(any("pr merge" in c for c in self.chamadas()))

    def test_sem_a_opcao_o_rotulo_pedido_e_ausente_continua_parando(self):
        self._espera_rotulo(2)
        r = self.fechar("p1", "--ref", "melhoria/x", "--espera", "60")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("passo 5", r.stderr)
        self.assertFalse(any("pr merge" in c for c in self.chamadas()))

    def _com_diff_em(self, caminho):
        self.git("switch", "-q", "melhoria/x")
        alvo = self.proj / caminho
        alvo.parent.mkdir(parents=True, exist_ok=True)
        alvo.write_text("x\n")
        self.git("add", caminho)
        self.git("commit", "-q", "-m", "feat: controle")
        self.git("push", "-q", "origin", "melhoria/x")
        self.git("switch", "-q", "develop")

    def test_dry_run_avisa_quando_o_diff_toca_caminho_de_controle_da_catraca(self):
        self._com_diff_em("hooks/parecer.py")
        r = self.fechar("p1", "--ref", "melhoria/x", "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("hooks/parecer.py", r.stdout)
        self.assertIn("rótulo", r.stdout)
        self.assertEqual(self.chamadas(), [])

    def test_dry_run_nao_avisa_sem_caminho_de_controle(self):
        r = self.fechar("p1", "--ref", "melhoria/x", "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("vai ser pedido", r.stdout)
        self.assertNotIn("aviso", r.stdout)
        self.assertNotIn("aviso", r.stderr)

    def test_dry_run_avisa_quando_nao_consegue_ler_o_diff(self):
        self.git("update-ref", "-d", "refs/remotes/origin/develop")  # sem a base aqui, o diff da catraca falha
        r = self.fechar("p1", "--ref", "melhoria/x", "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("não consegui conferir", r.stdout)

    def test_dry_run_descreve_o_nome_e_o_numero_do_pr_que_os_passos_usam(self):
        r = self.fechar("p1", "--ref", "melhoria/x", "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("pr p1 --ref refs/heads/melhoria/x --base", r.stdout)
        self.assertIn("gh pr checks <número do PR", r.stdout)
        self.assertIn("gh pr view <número do PR", r.stdout)
        self.assertNotIn("pr checks melhoria/x", r.stdout)
        self.assertNotIn("pr view melhoria/x", r.stdout)
        self.assertIn("gh pr merge melhoria/x", r.stdout)  # o passo 6 roda por nome
        self.assertEqual(self.chamadas(), [])


    def test_lista_de_controles_vem_da_catraca_e_nao_e_copiada_no_script(self):
        codigo = SCRIPT.read_text()
        self.assertIn("catraca.py", codigo)
        spec = importlib.util.spec_from_file_location("catraca_lida", RAIZ / "tests" / "catraca.py")
        catraca = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(catraca)
        self.assertGreater(len(catraca.PROTEGIDOS), 5)
        for caminho in catraca.PROTEGIDOS:
            if caminho == "tests/catraca.py":  # o próprio arquivo da lista, que o script precisa citar para carregá-la
                continue
            self.assertNotIn(caminho, codigo)

    def test_commit_novo_na_branch_durante_a_espera_impede_o_merge(self):
        (self.estado / "head").write_text("0" * 40)
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("passo 6", r.stderr)
        self.assertFalse((self.estado / "estado").exists())
        self.assertEqual(self.git("branch", "--list", "melhoria/x"), "melhoria/x")

    def test_merge_passa_quando_o_head_confere(self):
        (self.estado / "head").write_text(self.git("rev-parse", "melhoria/x"))
        self.assertEqual(self.fechar("p1", "--ref", "melhoria/x").returncode, 0)

    def test_pr_aberto_para_a_main_e_recusado_no_passo_3(self):
        (self.estado / "aberto").write_text("7 main\n")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("passo 3", r.stderr)
        self.assertFalse(any("pr merge" in c or "pr create" in c for c in self.chamadas()))

    def test_base_que_vira_main_antes_do_merge_e_recusada(self):
        (self.estado / "pre").write_text("main false\n")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("passo 6", r.stderr)
        self.assertFalse(any("pr merge" in c for c in self.chamadas()))

    def test_variaveis_de_teste_sem_a_trava_sao_ignoradas_com_aviso(self):
        env = {k: v for k, v in self.env.items() if k != "FORGE_FECHAR_TESTE"}
        vazio = self.tmp / "vazio"
        vazio.mkdir()
        env["PATH"] = f"{vazio}:/usr/bin:/bin"
        env.pop("FORGE_FECHAR_INTERVALO")
        r = subprocess.run(["bash", str(SCRIPT), "p1", "--ref", "melhoria/x"], cwd=self.proj, env=env,
                           capture_output=True, text=True, timeout=60)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("só valem com FORGE_FECHAR_TESTE=1", r.stderr)
        self.assertEqual(self.chamadas(), [])

    def test_ref_invalido_e_recusado(self):
        for ref in ("-x", "a..b", "a b"):
            r = self.fechar("p1", "--ref", ref)
            self.assertNotEqual(r.returncode, 0, ref)
            self.assertIn("nome de branch válido", r.stderr)
        self.assertEqual(self.chamadas(), [])

    def merges(self):
        return [c for c in self.chamadas() if c.startswith("gh pr merge")]

    def criacoes(self):
        return [c for c in self.chamadas() if c.startswith("gh pr create")]

    def test_estado_desconhecido_e_relido_e_merged_nao_abre_pr_nem_mescla_de_novo(self):
        (self.estado / "falha_estado").write_text("2")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(len(self.criacoes()), 1)
        self.assertEqual(len(self.merges()), 1)
        self.assertNotIn("melhoria/x", self.git("ls-remote", "origin", "refs/heads/melhoria/x"))

    def test_estado_desconhecido_nas_tres_leituras_para_sem_repetir_o_merge(self):
        (self.estado / "falha_estado").write_text("3")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("passo 6", r.stderr)
        self.assertEqual(len(self.merges()), 1)

    def test_nova_rodada_com_pr_ja_mesclado_no_head_nao_abre_pr_nem_mescla(self):
        sha = self.git("rev-parse", "melhoria/x")
        (self.estado / "lista_extra").write_text(f"234 MERGED develop {sha}\n")
        (self.estado / "estado").write_text("MERGED")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(self.criacoes(), [])
        self.assertEqual(self.merges(), [])
        self.assertNotIn("melhoria/x", self.git("ls-remote", "origin", "refs/heads/melhoria/x"))
        self.assertEqual(self.git("branch", "--list", "melhoria/x"), "")

    def test_pr_mesclado_com_outro_head_nao_impede_o_pr_novo(self):
        (self.estado / "lista_extra").write_text(f"234 MERGED develop {'0' * 40}\n")
        self.assertEqual(self.fechar("p1", "--ref", "melhoria/x").returncode, 0)
        self.assertEqual(len(self.criacoes()), 1)
        self.assertEqual(len(self.merges()), 1)

    def test_head_ja_mesclado_na_base_nao_abre_pr(self):
        self.git("merge", "-q", "--no-ff", "melhoria/x", "-m", "merge x")
        self.git("push", "-q", "origin", "develop")
        self.git("fetch", "-q", "origin")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(self.criacoes(), [])
        self.assertEqual(self.merges(), [])
        self.assertEqual(self.git("branch", "--list", "melhoria/x"), "")

    def test_502_na_leitura_do_pr_repete_e_passa(self):
        (self.estado / "falha_lista").write_text("2")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(len([c for c in self.chamadas() if c.startswith("gh pr list")]), 3)
        self.assertEqual(len(self.criacoes()), 1)

    def test_502_na_leitura_do_pr_em_tres_tentativas_para_sem_abrir_pr(self):
        (self.estado / "falha_lista").write_text("3")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("passo 3", r.stderr)
        self.assertEqual(self.criacoes(), [])
        self.assertEqual(self.merges(), [])

    def test_502_na_leitura_dos_checks_repete_e_passa(self):
        (self.estado / "falha_checks").write_text("2")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(len(self.merges()), 1)

    def test_502_nos_checks_em_tres_leituras_seguidas_para_no_passo_4(self):
        (self.estado / "falha_checks").write_text("3")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("passo 4", r.stderr)
        self.assertEqual(self.merges(), [])

    def test_502_no_merge_nao_repete_o_merge(self):
        (self.estado / "merge_502").write_text("")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("passo 6", r.stderr)
        self.assertEqual(len(self.merges()), 1)
        self.assertEqual(self.git("branch", "--list", "melhoria/x"), "melhoria/x")

    def test_merge_com_erro_mas_pr_merged_segue_sem_repetir(self):
        (self.estado / "merge_502_mas_mescla").write_text("")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(len(self.merges()), 1)

    def test_502_no_push_delete_da_limpeza_repete_e_apaga(self):
        (self.estado / "falha_delete").write_text("2")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(len([c for c in self.chamadas() if c.startswith("git push origin --delete")]), 3)
        self.assertNotIn("melhoria/x", self.git("ls-remote", "origin", "refs/heads/melhoria/x"))

    def test_push_delete_que_falha_tres_vezes_so_avisa(self):
        (self.estado / "falha_delete").write_text("9")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 3, r.stderr)
        self.assertIn("não apaguei a branch remota", r.stderr)
        self.assertEqual(len([c for c in self.chamadas() if c.startswith("git push origin --delete")]), 3)

    def test_criacao_de_pr_ready_e_merge_nunca_passam_pela_repeticao(self):
        codigo = [l for l in SCRIPT.read_text().splitlines() if not l.lstrip().startswith("#")]
        for l in codigo:
            if any(t in l for t in ("pr merge", "pr create", "pr ready")):
                self.assertNotIn("ler ", l)
                self.assertNotIn("repetir ", l)

    def test_modelo_de_pr_traz_o_item_do_rotulo_desmarcado_igual_ao_do_script(self):
        modelo = (RAIZ / ".github" / "pull_request_template.md").read_text(encoding="utf-8")
        itens = [l for l in modelo.splitlines() if "afrouxa-regra" in l]
        self.assertEqual(len(itens), 1)
        self.assertTrue(itens[0].startswith("- [ ] "))
        self.assertIn(itens[0].replace("`", "\\`"), SCRIPT.read_text(encoding="utf-8"))

    def test_limpeza_apaga_a_branch_remota_por_refs_heads(self):
        self.assertIn('git push origin --delete "refs/heads/$ref"', SCRIPT.read_text())

    # ---- LSREMOTE-EXATO: `git ls-remote origin refs/heads/<ref>` casa pelo fim do nome; só a coluna 2 igual ao nome inteiro vale ----
    def isca(self, nome, sha):
        """Põe no servidor outra branch cujo nome termina em /refs/heads/<nome>, com outro sha, listada antes dela (a/ < d, m)."""
        self.git("push", "-q", "origin", f"{sha}:refs/heads/a/refs/heads/{nome}")
        self.assertEqual(len(self.git("ls-remote", "origin", f"refs/heads/{nome}").splitlines()), 2)

    def test_lsremote_exato_isca_com_o_mesmo_fim_nao_engana_o_passo_2_nem_a_limpeza(self):
        self.isca("melhoria/x", self.git("rev-parse", "develop"))
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn("remota=ok", r.stdout)
        self.assertEqual(self.git("ls-remote", "--heads", "origin", "melhoria/x").split()[1:],
                         ["refs/heads/a/refs/heads/melhoria/x"])  # a isca fica; só a branch da entrega sai

    def test_lsremote_exato_isca_da_base_nao_engana_o_passo_2b(self):
        self.isca("develop", self.git("rev-parse", "melhoria/x"))
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertNotIn("passo 2b", r.stderr)

    def test_lsremote_exato_isca_nao_engana_a_conferencia_depois_do_delete_que_falhou(self):
        self.isca("melhoria/x", self.git("rev-parse", "develop"))
        (self.estado / "delete_apaga_e_falha").write_text("1")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn("já não existe no servidor", r.stdout)

    def test_lsremote_exato_um_ajudante_unico_le_a_branch_remota(self):
        codigo = [l for l in SCRIPT.read_text().splitlines() if not l.lstrip().startswith(("#", "echo", "passo"))]
        chamadas = [l for l in codigo if "ls-remote" in l and "|ls-remote|" not in l and "|ls-remote)" not in l]  # os padrões dos case do git_ambiente não são chamada
        self.assertEqual(len(chamadas), 1, chamadas)
        corpo = SCRIPT.read_text().split("remoto_exato() {", 1)[1].split("\n}", 1)[0]
        self.assertIn(chamadas[0].strip(), corpo)  # a única chamada é a do ajudante
        self.assertIn("$2 == r", corpo)  # e o ajudante filtra a coluna 2 pelo nome inteiro

    # ---- SHELLCHECK-FECHAR: o forge-fechar passa no shellcheck e está na lista do shellcheck do CI ----
    def test_shellcheck_fechar_esta_na_lista_do_ci(self):
        # COBERTURA-P6: a lista do CI vem do shebang (tests.test_pre_push_afetados.ShellcheckPeloShebang roda o passo); o
        # forge-fechar entra porque a primeira linha dele é de bash.
        ci = (RAIZ / ".github/workflows/ci.yml").read_text()
        self.assertIn("'#!'*bash*|'#!'*/sh|'#!'*' sh') lista+=(\"$f\")", ci)
        self.assertRegex(SCRIPT.read_text().splitlines()[0], r"^#!.*bash")

    def test_shellcheck_fechar_passa_limpo(self):
        if shutil.which("shellcheck") is None:
            self.skipTest("AVISO: shellcheck fora do PATH; o CI roda este passo")
        r = subprocess.run(["shellcheck", str(SCRIPT)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_fechar_sem_a_e_b_ou_c_solto(self):
        # O shellcheck do runner (pacote do Ubuntu, mais velho que o local) acusa SC2015 em `A && B || C`; o local não.
        # O teste recusa a forma na fonte, qualquer que seja a versão do shellcheck instalada.
        import re
        achados = []
        for n, linha in enumerate(SCRIPT.read_text().splitlines(), 1):
            t = linha.strip()
            if t.startswith("#"):
                continue
            t = re.sub(r'"(?:\\.|[^"\\])*"|\'[^\']*\'', '""', t)  # texto entre aspas
            ant = None
            while ant != t:  # tira grupos internos: $(...), (...), { ...; }, [[ ... ]], [ ... ]
                ant = t
                t = re.sub(r'\$?\([^()]*\)|\{ [^{}]*\}|\[\[ .*?\]\]|\[ [^\[\]]*\]', 'G', t)
            if re.search(r'&&.*\|\|', t):
                achados.append(f"{n}: {linha.strip()}")
        self.assertEqual(achados, [], "use `if ! { A && B; }; then C; fi`: " + "\n".join(achados))

    def test_espera_os_checks_aparecerem_em_pr_recem_aberto(self):
        (self.estado / "sem_checks_ate").write_text("6")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(any("pr merge" in c for c in self.chamadas()))

    def test_sem_checks_ate_o_limite_para_no_passo_4(self):
        (self.estado / "sem_checks_ate").write_text("999")
        r = self.fechar("p1", "--ref", "melhoria/x", "--espera", "0")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("passo 4", r.stderr)
        self.assertFalse(any("pr merge" in c for c in self.chamadas()))

    def test_pr_em_rascunho_vira_pronto_antes_do_merge(self):
        (self.estado / "pre").write_text("develop true\n")
        self.assertEqual(self.fechar("p1", "--ref", "melhoria/x").returncode, 0)
        chamadas = self.chamadas()
        self.assertLess(chamadas.index("gh pr ready melhoria/x"),
                        next(i for i, c in enumerate(chamadas) if "pr merge" in c))

    def test_erro_do_gh_no_passo_5_para_o_fluxo(self):
        (self.estado / "falha_leitura").write_text("")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("passo 5", r.stderr)
        self.assertFalse(any("pr merge" in c for c in self.chamadas()))

    def test_recusa_rodar_fora_do_repositorio_do_forge(self):
        (self.proj / ".claude-plugin" / "plugin.json").write_text('{"name": "outro"}\n')
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("não é o repositório do Forge", r.stderr)
        self.assertEqual(self.chamadas(), [])

    def test_script_nunca_usa_force_no_verify_nem_rotulo(self):
        codigo = "\n".join(l for l in SCRIPT.read_text().splitlines() if not l.lstrip().startswith("#"))
        for proibido in ("--force", "--no-verify", "--add-label", "gh label", "-u origin", "origin main"):
            self.assertNotIn(proibido, codigo)


    def test_log_em_arquivo_com_um_registro_por_passo_e_caminho_na_primeira_linha(self):
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        primeira = r.stdout.splitlines()[0]
        self.assertTrue(primeira.startswith("log: "), primeira)
        log = Path(primeira[len("log: "):])
        self.assertTrue(log.is_file())
        self.assertEqual(log.parent, self.tmp / "logs")
        linhas = log.read_text().splitlines()
        for n in "1234567":
            self.assertEqual(sum(1 for x in linhas if f" [{n}] " in x), 1, (n, linhas))
        self.assertTrue(all(x[:4].isdigit() and x[10] == "T" for x in linhas), linhas)
        self.assertTrue(any("Entrega p1 fechada em develop." in x for x in linhas[-4:]), linhas)  # stderr do git pode chegar depois
        self.assertTrue(linhas[-1].endswith(" fim: código 0"), linhas[-1])
        self.assertEqual(oct(log.stat().st_mode & 0o777), "0o600")

    def test_log_tambem_guarda_a_saida_de_erro_e_mascara_segredo(self):
        (self.estado / "checks").write_text("bateria\tfail\t1m\thttps://x/?token=ghp_ABCDEF123456\n")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertNotEqual(r.returncode, 0)
        log = Path(r.stdout.splitlines()[0][len("log: "):])
        texto = log.read_text()
        self.assertIn("parou no passo 4", texto)
        self.assertNotIn("ghp_ABCDEF123456", texto)
        self.assertIn("ghp_ABCDEF123456", r.stderr)  # a tela continua igual

    def test_dry_run_tambem_grava_o_log(self):
        r = self.fechar("p1", "--ref", "melhoria/x", "--dry-run")
        log = Path(r.stdout.splitlines()[0][len("log: "):])
        self.assertIn("[7]", log.read_text())

    # ---- C1: log endurecido (L1 a L6) ----
    def fechar_sem(self, *args, remover=(), **extra):
        env = {k: v for k, v in self.env.items() if k not in remover}
        env.update(extra)
        return subprocess.run(["bash", str(SCRIPT), *args], cwd=self.proj, env=env, capture_output=True, text=True,
                              timeout=60)

    def log_de(self, r):
        return Path(r.stdout.splitlines()[0][len("log: "):])

    def test_l1_pasta_padrao_e_por_usuario_com_xdg_ou_tmp(self):
        xdg, tmpd = self.tmp / "xdg", self.tmp / "tmpd"
        xdg.mkdir()
        tmpd.mkdir()
        r = self.fechar_sem("p1", "--ref", "melhoria/x", "--dry-run", remover=("FORGE_FECHAR_LOG_DIR",),
                            XDG_RUNTIME_DIR=str(xdg), TMPDIR=str(tmpd))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.log_de(r).parent, xdg / "forge-fechar-logs")
        self.assertEqual(oct((xdg / "forge-fechar-logs").stat().st_mode & 0o777), "0o700")
        r = self.fechar_sem("p1", "--ref", "melhoria/x", "--dry-run", remover=("FORGE_FECHAR_LOG_DIR", "XDG_RUNTIME_DIR"),
                            TMPDIR=str(tmpd))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.log_de(r).parent, tmpd / f"forge-fechar-logs-{os.getuid()}")

    def test_l1_recusa_pasta_que_e_link_ou_nao_e_diretorio(self):
        alvo = self.tmp / "alvo"
        alvo.mkdir(mode=0o700)
        link = self.tmp / "link"
        link.symlink_to(alvo)
        r = self.fechar("p1", "--ref", "melhoria/x", "--dry-run", FORGE_FECHAR_LOG_DIR=str(link))
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("link simbólico", r.stderr)
        self.assertEqual(list(alvo.iterdir()), [])
        arquivo = self.tmp / "arquivo"
        arquivo.write_text("x\n")
        r = self.fechar("p1", "--ref", "melhoria/x", "--dry-run", FORGE_FECHAR_LOG_DIR=str(arquivo))
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(arquivo.read_text(), "x\n")

    def test_l1_arquivo_do_log_vem_de_mktemp_e_e_600(self):
        r = self.fechar("p1", "--ref", "melhoria/x", "--dry-run")
        a, b = self.log_de(r), self.log_de(self.fechar("p1", "--ref", "melhoria/x", "--dry-run"))
        self.assertNotEqual(a, b)
        self.assertEqual(oct(a.stat().st_mode & 0o777), "0o600")

    SEGREDOS = (
        ("GH_TOKEN=abc123segredo", "abc123segredo"),
        ("export MEU_SECRET=segredo9", "segredo9"),
        ("DB_PASSWORD=senha777", "senha777"),
        ('{"token": "valorjson1"}', "valorjson1"),
        ("https://usuario:senhaurl@github.com/x", "senhaurl"),
        ("Authorization: Basic dXNlcjpwYXNzd29yZA==", "dXNlcjpwYXNzd29yZA"),
        ("authorization: token zzz999", "zzz999"),
        ("Basic dXNlcjpwYXNzd29yZA==", "dXNlcjpwYXNzd29yZA"),
        ("BEARER segredo5", "segredo5"),
        ("https://x/?access_token=qwerty42&a=1", "qwerty42"),
        ("TOKEN=maiusculo1", "maiusculo1"),
        ("Bearer abc123", "abc123"),
        ("token=abc", "=abc"),
    )

    def test_l2_mascara_cada_forma_de_segredo_no_log_e_mantem_a_tela(self):
        for linha, segredo in self.SEGREDOS:
            with self.subTest(linha=linha):
                (self.estado / "checks").write_text(f"bateria\tfail\t1m\t{linha}\n")
                r = self.fechar("p1", "--ref", "melhoria/x")
                self.assertNotEqual(r.returncode, 0)
                self.assertIn(segredo, r.stderr)
                self.assertNotIn(segredo, self.log_de(r).read_text())

    def test_l2_mascara_o_token_do_github_solto_de_cada_prefixo(self):
        """FECHAR-MASCARA-REGRA-GH-SEM-TESTE: sem `token=` antes, só a regra dos prefixos do GitHub o mascara."""
        prefixos = [f"gh{letra}" + "_" for letra in "pousr"] + ["github" + "_pat_"]  # em partes: não parece segredo de verdade
        valor = "Solto" + "_Valor7"  # maiúscula, `_` e dígito: a máscara que cobre só parte do valor deixa sobra no log
        (self.estado / "checks").write_text("bateria\tfail\t1m\t" + " ".join(p + valor for p in prefixos) + "\n")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertNotEqual(r.returncode, 0)
        log = self.log_de(r).read_text()
        self.assertIn(" ".join(p + valor for p in prefixos), r.stderr)
        self.assertNotIn(valor, log)
        self.assertIn(" ".join(f"{p}***" for p in prefixos) + "\n", log)

    def test_l3_a_mascara_nao_troca_prosa_com_a_palavra_token(self):
        for linha in ("token inválido", "o token expirou", "o token foi lido"):
            with self.subTest(linha=linha):
                (self.estado / "checks").write_text(f"bateria\tfail\t1m\t{linha}\n")
                r = self.fechar("p1", "--ref", "melhoria/x")
                self.assertIn(linha, self.log_de(r).read_text())

    def test_l4_retencao_apaga_so_log_velho_do_proprio_nome_dentro_da_pasta(self):
        logs = self.tmp / "logs"
        logs.mkdir(mode=0o700)
        velho = logs / "forge-fechar-velho-1.log"
        novo = logs / "forge-fechar-novo-1.log"
        outro = logs / "outro-nome.log"
        alvo = self.tmp / "fora.log"
        link = logs / "forge-fechar-link-1.log"
        for f in (velho, novo, outro, alvo):
            f.write_text("x\n")
        link.symlink_to(alvo)
        antigo = 1_000_000_000
        for f in (velho, outro, alvo):
            os.utime(f, (antigo, antigo))
        os.utime(link, (antigo, antigo), follow_symlinks=False)
        r = self.fechar("p1", "--ref", "melhoria/x", "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(velho.exists())
        self.assertTrue(novo.exists())
        self.assertTrue(outro.exists())
        self.assertTrue(alvo.exists())

    def test_l5_todo_log_termina_em_fim_codigo_inclusive_em_erro(self):
        r = self.fechar("p1", "--ref", "melhoria/x", CHECK_RC="1")
        self.assertNotEqual(r.returncode, 0)
        linhas = self.log_de(r).read_text().splitlines()
        # stdout e stderr têm registradores próprios, sem ordem entre si (contrato do registrar): a parada é a última linha [err],
        # não uma das três últimas (CI do PR 547, Python 3.14, parte 2/3: o "[1] pareceres" do stdout gravado depois do [err])
        erros = [x for x in linhas[:-1] if " [err] " in x]
        self.assertTrue(erros and "parou no passo 1" in erros[-1], linhas)
        self.assertTrue(linhas[-1].endswith(" fim: código 1"), linhas)
        r = self.fechar("p1", "--ref", "melhoria/x", "--dry-run")
        self.assertTrue(self.log_de(r).read_text().splitlines()[-1].endswith(" fim: código 0"))
        self.assertIn("fim: código 0", r.stdout)

    def test_l5_registrador_de_stderr_lento_ainda_grava_a_parada_antes_do_fim(self):
        # TESTE-FECHAR-L5-CORRIDA (v0478): a corrida do L5 com o tempo a favor do defeito. O `sed` do mascarar atrasa 1 s só a linha da
        # parada; o `fim` espera o registrador de stderr (wait) antes do `fim: código`, então a ordem sai a mesma de qualquer máquina.
        lento = self.tmp / "bin" / "sed"
        lento.write_text('#!/usr/bin/env bash\nif [ "${1-}" = -E ]; then\n  e="$(cat)"\n  case "$e" in *"parou no passo"*) sleep 1 ;; esac\n'
                         f'  printf "%s" "$e" | exec {shutil.which("sed")} "$@"\nfi\nexec {shutil.which("sed")} "$@"\n', encoding="utf-8")
        lento.chmod(0o755)
        r = self.fechar("p1", "--ref", "melhoria/x", CHECK_RC="1")
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        linhas = self.log_de(r).read_text().splitlines()
        self.assertTrue(linhas[-1].endswith(" fim: código 1"), linhas)
        erros = [x for x in linhas if " [err] " in x]
        self.assertIn("[err] forge-fechar: parou no passo 1", erros[-1], linhas)

    def test_l6_stderr_vai_ao_log_com_prefixo_err_e_sem_linha_partida(self):
        (self.estado / "checks").write_text("bateria\tfail\t1m\turl\n")
        r = self.fechar("p1", "--ref", "melhoria/x")
        linhas = self.log_de(r).read_text().splitlines()
        erros = [x for x in linhas if " [err] " in x]
        self.assertTrue(any("parou no passo 4" in x for x in erros), linhas)
        self.assertFalse(any("[4] checks" in x and "[err]" in x for x in linhas))
        self.assertTrue(all(x[:4].isdigit() and x[10] == "T" and x[19] == "Z" for x in linhas), linhas)

    # ---- C2: número da execução e do job de cada check no log ----
    def test_c2_log_traz_run_e_job_de_cada_check_o_head_e_o_commit_do_merge(self):
        (self.estado / "checks").write_text(
            "bateria\tpass\t5m\thttps://github.com/o/r/actions/runs/111/job/222\n"
            "bateria (python 3.14)\tpass\t5m\thttps://github.com/o/r/actions/runs/111/job/223\n"
            "catraca\tpass\t5s\thttps://github.com/o/r/actions/runs/333/job/444\n"
            "extra\tskipping\t0\thttps://exemplo.test/sem-padrao?token=ghp_SEGREDO123\n")
        (self.estado / "merge_commit").write_text("abc123def456")
        sha = self.git("rev-parse", "melhoria/x")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        texto = self.log_de(r).read_text()
        for esperado in ("check bateria pass run=111 job=222", "check catraca pass run=333 job=444",
                         "check extra skipping run=? job=?", f"head: {sha}", "merge: abc123def456"):
            self.assertIn(esperado, r.stdout)
            self.assertIn(esperado, texto)
        self.assertNotIn("ghp_SEGREDO123", texto)
        self.assertLess(texto.index("check bateria"), texto.index("[6] "))
        self.assertLess(texto.index("[6] "), texto.index("merge: abc123def456"))

    def test_c2_check_vermelho_continua_parando_sem_linhas_de_resumo(self):
        (self.estado / "checks").write_text("bateria\tfail\t1m\thttps://github.com/o/r/actions/runs/1/job/2\n")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertNotEqual(r.returncode, 0)
        self.assertNotIn("check bateria", r.stdout)
        self.assertNotIn("checks verdes", r.stdout)

    def test_c2_contagem_pendente_so_quando_muda(self):
        (self.estado / "checks").write_text("bateria\tpending\t0\turl\ncatraca\tpass\t1s\turl\n")
        r = self.fechar("p1", "--ref", "melhoria/x", "--espera", "2", FORGE_FECHAR_INTERVALO="1")
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(r.stdout.count("checks: pass=1 pendentes=1"), 1, r.stdout)

    # ---- C3: limpeza como função única e modo --limpar ----
    def com_worktree(self):
        # WORKTREE-REMOVE-LIMPAR-E-FECHAR: a worktree sai pelo `forge-copia limpar`, que só apaga na pasta das cópias (HOME/.forge-contrib)
        wt = self.tmp / ".forge-contrib" / "wt" / "wt-x"
        wt.parent.mkdir(parents=True, exist_ok=True)
        self.git("worktree", "add", "-q", str(wt), "melhoria/x")
        return wt

    def resumo(self, r):
        return [l for l in r.stdout.splitlines() if l.startswith("limpeza: ")]

    def marcas(self, prefixo):
        return [i for i, c in enumerate(self.chamadas()) if c.startswith(prefixo)]

    def arvores(self):
        return [l for l in self.git("worktree", "list", "--porcelain").splitlines() if l.startswith("worktree ")]

    def test_c3_worktree_travada_fica_pendente_com_o_comando_do_forge_copia_e_codigo_3(self):
        wt = self.com_worktree()
        self.git("worktree", "lock", str(wt))
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 3, r.stderr + r.stdout)
        self.assertEqual(self.resumo(r), ["limpeza: remota=ok worktree=pendente branch=pendente clone=nenhum"])
        self.assertIn("worktree travada", r.stderr)
        self.assertIn(f"forge-copia limpar {wt}", r.stdout)
        self.assertIn("git branch -D melhoria/x", r.stdout)
        self.assertEqual(self.marcas("git worktree prune"), [])
        self.assertTrue(wt.exists())
        self.assertEqual(self.git("branch", "--list", "melhoria/x"), "+ melhoria/x")
        self.assertNotIn("melhoria/x", self.git("ls-remote", "origin", "refs/heads/melhoria/x"))
        self.assertIn("Entrega p1 fechada em develop", r.stdout)
        self.assertTrue(self.log_de(r).read_text().splitlines()[-1].endswith(" fim: código 3"))

    def test_c3_worktree_suja_so_avisa_sem_forcar(self):
        wt = self.com_worktree()
        (wt / "rascunho").write_text("não commitado\n")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 3, r.stderr + r.stdout)
        self.assertEqual(self.resumo(r), ["limpeza: remota=ok worktree=pendente branch=pendente clone=nenhum"])
        self.assertTrue((wt / "rascunho").exists())
        self.assertNotIn("--force", self.registro.read_text())  # o texto do git ("use --force") é dele, não uma chamada do script
        self.assertNotIn("--force", SCRIPT.read_text().replace("# ", "#"). split("limpar_entrega() {")[1].split("\n}\n")[0])

    def test_c3_ordem_worktree_depois_branch_e_por_ultimo_o_push_delete(self):
        self.com_worktree()
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        (w,), (b,), (d,) = (self.marcas("forge-copia gh"), self.marcas("git branch -D"),
                            self.marcas("git push origin --delete"))
        self.assertLess(w, b)
        self.assertLess(b, d)

    def test_c3_branch_com_commit_alem_do_mesclado_nao_e_apagada(self):
        sha = self.git("rev-parse", "melhoria/x")
        (self.estado / "lista_extra").write_text(f"234 MERGED develop {sha}\n")
        self.git("switch", "-q", "melhoria/x")
        (self.proj / "novo").write_text("depois do merge\n")
        self.git("add", "novo")
        self.git("commit", "-q", "-m", "feat: depois do merge")
        self.git("switch", "-q", "develop")
        r = self.fechar("p1", "--ref", "melhoria/x", "--limpar")
        self.assertEqual(r.returncode, 3, r.stderr + r.stdout)
        self.assertEqual(self.resumo(r), ["limpeza: remota=ok worktree=ok branch=pendente clone=nenhum"])
        self.assertEqual(self.marcas("git branch -D"), [])
        self.assertEqual(self.git("branch", "--list", "melhoria/x"), "melhoria/x")

    def test_c3_branch_remota_com_commit_alem_do_mesclado_nao_e_apagada(self):
        sha = self.git("rev-parse", "melhoria/x")
        (self.estado / "lista_extra").write_text(f"234 MERGED develop {sha}\n")
        self.git("switch", "-q", "melhoria/x")
        (self.proj / "novo").write_text("depois do merge\n")
        self.git("add", "novo")
        self.git("commit", "-q", "-m", "feat: depois do merge")
        self.git("push", "-q", "origin", "melhoria/x")
        novo = self.git("rev-parse", "melhoria/x")
        self.git("reset", "-q", "--hard", sha)
        self.git("switch", "-q", "develop")
        r = self.fechar("p1", "--ref", "melhoria/x", "--limpar")
        self.assertEqual(r.returncode, 3, r.stderr + r.stdout)
        self.assertEqual(self.resumo(r), ["limpeza: remota=pendente worktree=ok branch=ok clone=nenhum"])
        self.assertEqual(self.marcas("git push origin --delete"), [])
        self.assertIn(novo, self.git("ls-remote", "origin", "refs/heads/melhoria/x"))

    def test_c3_limpar_sem_prova_de_pr_merged_recusa_e_nao_apaga_nada(self):
        self.com_worktree()
        r = self.fechar("p1", "--ref", "melhoria/x", "--limpar")
        self.assertNotEqual(r.returncode, 0)
        self.assertNotEqual(r.returncode, 3)
        self.assertIn("sem prova", r.stderr)
        self.assertEqual(self.marcas("git "), [])
        self.assertIn("melhoria/x", self.git("ls-remote", "origin", "refs/heads/melhoria/x"))
        self.assertEqual(self.git("branch", "--list", "melhoria/x"), "+ melhoria/x")
        # PR aberto, ou mesclado em outra base ou com outro head, também não é prova
        for extra in (f"7 OPEN develop {'a' * 40}\n", f"8 MERGED main {self.git('rev-parse', 'melhoria/x')}\n"):
            (self.estado / "lista_extra").write_text(extra)
            r = self.fechar("p1", "--ref", "melhoria/x", "--limpar")
            self.assertNotEqual(r.returncode, 0, extra)
            self.assertEqual(self.marcas("git "), [])

    def test_c3_limpar_com_prova_apaga_e_repete_sem_efeito_colateral(self):
        wt = self.com_worktree()
        sha = self.git("rev-parse", "melhoria/x")
        (self.estado / "lista_extra").write_text(f"234 MERGED develop {sha}\n")
        r = self.fechar("p1", "--ref", "melhoria/x", "--limpar")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(self.resumo(r), ["limpeza: remota=ok worktree=ok branch=ok clone=nenhum"])
        self.assertFalse(wt.exists())
        self.assertEqual(self.git("branch", "--list", "melhoria/x"), "")
        self.assertNotIn("melhoria/x", self.git("ls-remote", "origin", "refs/heads/melhoria/x"))
        self.assertFalse(any(c.startswith(("forge-check", "gh pr merge", "gh pr create")) for c in self.chamadas()))
        antes = self.chamadas()
        r = self.fechar("p1", "--ref", "melhoria/x", "--limpar")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(self.resumo(r), ["limpeza: remota=ok worktree=ok branch=ok clone=nenhum"])
        self.assertEqual([c for c in self.chamadas() if c.startswith("git ")], [c for c in antes if c.startswith("git ")])
        self.assertTrue(self.log_de(r).read_text().splitlines()[-1].endswith(" fim: código 0"))

    def test_c3_limpar_com_parte_ja_apagada_faz_so_o_que_falta(self):
        sha = self.git("rev-parse", "melhoria/x")
        (self.estado / "lista_extra").write_text(f"234 MERGED develop {sha}\n")
        self.git("branch", "-D", "melhoria/x")
        r = self.fechar("p1", "--ref", "melhoria/x", "--limpar")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(self.resumo(r), ["limpeza: remota=ok worktree=ok branch=ok clone=nenhum"])
        self.assertEqual(len(self.marcas("git push origin --delete")), 1)
        self.assertNotIn("melhoria/x", self.git("ls-remote", "origin", "refs/heads/melhoria/x"))

    def test_c3_limpar_continua_recusando_main_develop_homolog_e_dry_run_nao_apaga(self):
        for ref in ("main", "develop", "homolog"):
            r = self.fechar("p1", "--ref", ref, "--limpar")
            self.assertNotEqual(r.returncode, 0, ref)
            self.assertIn("R-FLUXO", r.stderr)
        r = self.fechar("p1", "--ref", "melhoria/x", "--limpar", "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.chamadas(), [])
        self.assertEqual(self.git("branch", "--list", "melhoria/x"), "melhoria/x")

    def test_c3_so_o_codigo_da_limpeza_vira_3_e_o_resto_segue_em_1(self):
        r = self.fechar("p1", "--ref", "melhoria/x", CHECK_RC="1")
        self.assertEqual(r.returncode, 1)

    def test_c3_a_limpeza_e_uma_funcao_chamada_do_passo_7_e_do_limpar(self):
        codigo = "\n".join(l for l in SCRIPT.read_text().splitlines() if not l.lstrip().startswith("#"))
        self.assertEqual(codigo.count("git branch -D \"$ref\""), 1)
        self.assertEqual(codigo.count('git push origin --delete "refs/heads/$ref"'), 1)
        self.assertGreaterEqual(codigo.count("limpar_entrega"), 3)


if __name__ == "__main__":
    unittest.main()
