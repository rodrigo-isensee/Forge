---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-contador-ref-atrasada
commit: 92b1eec50224fba50379889aa5617bc67b372adc
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049 (PR 1206, E1.354)

Escopo: `bin/forge-contador` (função nova `conferir_ref` e a chamada dela em `main`), o fragmento `changelog.d/v049-contador-ref-atrasada.md`, `tests/test_forge_contador.py` (classe `RefAtrasada`) e `tests/mutantes/v049-contador-ref-atrasada.json`, de `32df55bf` a `92b1eec5`.

## Gatilhos
Gatilhos: entrada de linha de comando (`--ref`) repassada ao git por um script de `bin/`. Afrouxa: não (nenhuma regra, guarda ou teste removido ou relaxado; a guarda do `-` inicial segue em `bin/forge-contador:204`).

## Conferência
- Injeção de argumento: a ref chega ao git só depois da guarda pré-existente `bin/forge-contador:204-205`, que recusa valor começando com `-` (vale para `--ref=-x` e `--ref -x`). Em `conferir_ref` a ref vai como argumento posicional depois de `--verify` (`:64`) e de `--symbolic-full-name` (`:66`), na lista de argumentos da chamada ao git (`:27`), sem shell: não vira opção nem comando. O `rev-parse --verify <ref>^{commit}` exige uma revisão única: intervalo (`a..b`) ou caminho (`ref:arq`) cai em erro do git, rc=2, antes de qualquer outro uso. Os valores derivados (`sha`, `remota`) vêm da saída do git: `sha` é hexadecimal e `remota` é `refs/remotes/origin/` + um nome completo de ref, nunca começando com `-`; ref que não é ramo local dá um nome inexistente e o aviso não sai (`:67-68`).
- Rede: nada novo. `rev-parse` e `rev-list --count` (`:64-72`) só leem o repositório local; a comparação é com a `origin/<ramo>` que o repositório já tem, sem fetch nem ls-remote novos.
- Segredo na saída: o stderr novo traz só a ref passada pelo próprio usuário, o nome `refs/remotes/origin/<ramo>` e prefixos de 12 caracteres de sha (`:65`, `:71-73`); nenhuma URL de remoto, credencial nem variável de ambiente. O stdout não muda.
- Testes: `RefAtrasada` cobre ref atrasada, em dia, remota, sem origin e inexistente (`tests/test_forge_contador.py:299-356`); rodei o arquivo afetado no head (53 testes, OK). CI do PR verde, fora o check que espera parecer.

## Sondas
- S1 · `forge-contador --ref=-c` · espera: recusa, rc=2 · obtido: "--ref '-c' começa com '-'", rc=2
- S2 · `forge-contador --ref=--exec=id` · espera: recusa, rc=2 · obtido: "--ref '--exec=id' começa com '-'", rc=2
- S3 · `forge-contador --ref=HEAD..develop` · espera: erro do git, rc=2 · obtido: "fatal: Needed a single revision", rc=2

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: leitura do diff, sondas locais acima e o arquivo de teste afetado; sem varredura de segredo, pois o diff não acrescenta configuração nem credencial.
