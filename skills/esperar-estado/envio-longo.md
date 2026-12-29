# O envio longo e o CI longo: detalhe

Parte da skill `esperar-estado`, num arquivo próprio porque o texto inteiro não cabe no teto de caracteres da
`SKILL.md` (diretriz 25 do dono: regra existente não se apaga nem se resume; o que não cabe muda de arquivo, com ponteiro).

## O código 8 do `gh pr checks` (regra 3)
A fonte do código 8 como checks pendentes é o `gh pr checks --help`, "Additional exit codes".
O `gh` também sai com 1 quando há uma falha e outros checks ainda pendentes, e com 8 quando só falta o parecer ou o
rótulo. Por isso os laços contam as linhas `pending` (o `awk` devolve o código): 8 com check pendente de verdade; 1 com
falha e nada pendente, ou com saída que não é lista de checks; 3 quando só restam `bateria`,
`bateria (pareceres)`, os status `bateria (espera parecer)` e `catraca (espera rótulo)` e os agregadores
`bateria (suíte verde, falta parecer)` e `catraca (conferência verde, falta rótulo)`, pendentes só enquanto estão na
fila ou rodando; 0 sem pendência nem falha. Os da `bateria` valem pelo nome exato; os do rótulo, pelo parêntese inteiro:
o nome `catraca` escrito no laço faz a `conformidade` recusá-lo. Só linhas de espera, sem nenhum check
concluído, é PR recém-aberto: segue pendente. O 0 e o 3 pedem ao menos um `pass`: a lista só com `skipping` sai 1, e o
resultado fora de `pass`, `fail`, `cancel`, `pending` e `skipping` conta como falha.

## Por que o estado do PR, e não os checks
Um check antigo pode seguir "em andamento" depois do PR integrado, e um laço só sobre os checks não termina.
O laço do PR sai no primeiro estado terminal que ler.

## Por que não `kill -0` na trava `pesado` (regra 5)
O pid de outro namespace não aparece, e a espera acaba cedo.

## Caminho literal nas três vezes
O laço do log cita o mesmo caminho literal nas três vezes, sem variável: com `$log`, o caminho que cita `.forge/` ou
outra marca de ação crítica é recusado pela `conformidade`.

## O `bin/forge-fechar <pedido> --ref <branch> --espera <s>` acima de 170 s
Vale a mesma forma do envio longo: lance-o no lugar de `<envio>`; o `fim=rc=<n>` é o código de saída dele (E1.774), e a
linha `fim: código <n>` do log diz o mesmo. 0 é fechado e limpo; o `fim=rc=3` é sucesso com pendência (integrado,
limpeza pendente), nunca falha (rode o comando da linha `limpeza:`, ou o `--limpar`); 1 parou; 4 outra sessão fecha o mesmo
PR; 5 integrado, mas o CI da `develop` depois dele não ficou verde (vermelho, cancelado ou sem fim no prazo): leia o
`aviso:` do passo 8 e trate a `develop` antes do próximo item; pode haver também limpeza pendente; 6 espera o rótulo do
dono (o mesmo comando retoma depois dele).

## Uma rodada do CI, pelo número
Para o PR, use o laço da `SKILL.md`; este é para uma rodada só, como a da `develop` ou a relançada. O número sai de
`gh run list --branch <branch>`. Troque `123` por ele e rode na pasta do repositório, em primeiro plano:

```bash
n=123; fim=""; for i in $(seq 1 5); do s=$(gh run view "$n" --json status,conclusion --jq '"rodada=\(.status)/\(.conclusion)."' 2>&1); c=$?; case "$c $s" in "0 "*"rodada=completed/success."*) fim=verde;; "0 "*"rodada=completed/cancelled."*) fim=cancelada;; "0 "*"rodada=completed/"*) fim=vermelho;; "0 "*"rodada="*) ;; *"HTTP 404"*) fim=inexistente;; *) fim=erro;; esac; [ -z "$fim" ] || break; sleep 30; done; echo "fim=${fim:-teto}"; [ -n "$fim" ]
```

O código é 1 só no `fim=teto`; nos outros é 0, como no laço do PR: decida pela linha `fim=`, não pelo código.

| Saída | O que fazer |
|---|---|
| `fim=verde` | A rodada passou: siga. |
| `fim=vermelho` | Terminou sem `success` (falha, prazo estourado, pulada): leia `gh run view <n> --log-failed`. |
| `fim=cancelada` | Não prova nada: ache a rodada que a substituiu com `gh run list --branch <branch>` e espere essa. |
| `fim=inexistente` | O GitHub respondeu 404: confira o número, a pasta do repositório e o acesso a ele; não repita. |
| `fim=erro` | O `gh` não leu a rodada (rede, credencial): relate. |
| `fim=teto` | Ainda na fila ou rodando: repita a chamada, até 20 vezes (50 min), e relate. |

## Pasta temporária no mesmo comando
O comando longo que escreve em pasta temporária cria a sua no mesmo comando, fora de `~/.forge-contrib` (o `mktemp -d`
usa o `TMPDIR` da sessão), e grava o log com caminho literal:

`TMPDIR=$(mktemp -d) <envio> > <log> 2>&1; echo "rc=$?" >> <log>`

## O CI longo do PR (regra 6): `forge-vigiar-ci`
Para a sessão principal, lance com o `run_in_background` o comando (no PATH com o plugin ativo; no Forge,
`bin/forge-vigiar-ci`), com o número do PR ou a branch e sem variável de shell (a `conformidade` recusa `$TMPDIR` ao
lado do `gh`). Troque `123` pelo número do PR:

```bash
forge-vigiar-ci 123
```

Ele relê o PR a cada 30 s e sai quando não resta check pendente e os exigidos já estão no rollup. A espera tem
prazo: `fim=incerto: <o que faltou>` (4, nunca é verde) na 40.ª leitura seguida com um exigido ausente e nenhum check em
andamento, ou na 720.ª no total. Veja por que o check não nasceu ou não termina, corrija e lance de novo. Sem nenhum
check (o status de espera não conta), ele para na 20.ª leitura seguida:
`fim=erro: nenhum check depois de 20 leituras` (2). O CI não nasceu: veja se há conflito com a base
(`gh pr view 123 --json mergeable`) e se o workflow disparou (`gh run list --branch <branch>`), corrija e lance de novo.

Exigidos: os do ruleset e da proteção da branch de destino do PR, lidos uma vez, mais os de
`--exige <check>`, que soma. Se o token não lê a proteção, o verde diz isso na linha (`fim=verde; a proteção de <base> não
foi lida: ...`, 0): confira os exigidos dela. Sem ruleset nem `--exige`, ele vira `fim=incerto` (4): diga-os com `--exige`.
Um exigido só conta em success. PR em conflito (`mergeable` CONFLICTING) sai antes do
rollup, e o verde só vale com o PR MERGEABLE (UNKNOWN relê, até 10 leituras com o CI verde). O nome de espera
(`bateria (espera parecer)`, `catraca (espera rótulo)`) nunca cobre o exigido. Saída: `fim=verde` (0), `fim=vermelho:
<checks>` (1, os reprovados, STALE inclusive, e o exigido pulado ou neutro), `fim=conflito` (1, o GitHub não roda o CI
nem mescla o PR em conflito: traga a base e envie de novo), `fim=espera: <nomes>` (3, só falta o exigido que tem o
nome de espera no rollup, concluído ou pendente: o parecer ou o rótulo; nunca é verde), `fim=incerto: <o que faltou>`
(4, o prazo acabou ou ninguém disse os exigidos), `fim=MERGED` (0) ou
`fim=CLOSED` (1) se o PR sai de `OPEN`, e `fim=erro` (2) se o `gh` não lê o PR, as regras do destino, o estado é
desconhecido ou o `mergeable` não chega no teto. O aviso é a saída da tarefa. Só leitura (`gh pr view`, `gh api`), sem
custo; nunca dentro de hook (ADR 0003).

## O laço do PR sem teto, à mão
Só onde o `forge-vigiar-ci` não existe (plugin anterior a ele), com o `run_in_background`; a mesma saída do laço com
teto, sem `fim=teto`. Troque `123` pelo número do PR:

```bash
n=123; sem=0; while :; do e=$(gh pr view "$n" --json state --jq .state 2>/dev/null) || { echo "fim=erro"; break; }; [ "$e" = OPEN ] || { echo "fim=$e"; break; }; s=$(gh pr checks "$n" 2>&1 | awk -F'\t' '{print} $2=="pass"{o=1} NF>1&&$2!~/^(pass|pending|skipping)$/{f=o=1} $2=="pending"{if($1~/^bateria( \(pareceres\))?$|^bateria \((espera|suíte verde, falta) parecer\)$|\((espera|conferência verde, falta) rótulo\)$/)e=1;else p=1} END{exit(p||e&&!o?8:f||!o?1:e?3:0)}'); c=$?; case $s in *"no checks reported"*) c=8; sem=$((sem+1));; *) sem=0;; esac; [ "$sem" -lt 4 ] || { echo "fim=sem-ci"; break; }; [ "$c" -eq 8 ] || { echo "fim=checks:$c"; break; }; sleep 30; done
```
