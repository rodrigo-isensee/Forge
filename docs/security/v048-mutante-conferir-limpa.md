---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-mutante-conferir-limpa
commit: 988d7765c9007ed769784cafdae99dca726cde2e
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-28
---
# Review de segurança: v048 (MUTANTE-CONFERIR-SPEC-DE-TESTE, E14.146)

1ª rodada no head 988d7765, base c6edfe25 (merge-base com a develop). O diff toca três arquivos, todos fora do código de execução: `tests/test_forge_mutante.py` (um teste novo em `ConferirTodas`, l. 1564-1578), `tests/mutantes/v048-mutante-conferir-spec-de-teste.json` (dois mutantes declarados) e o fragmento `changelog.d/v048-mutante-conferir-limpa.md`. `bin/forge-mutante` não muda (confirmado: `git diff --name-only c6edfe25 988d7765`).

## Gatilhos
Gatilhos: nenhum de execução; a guarda coberta (`validar_caminho`, `bin/forge-mutante:501`, e a validação da spec no `--conferir`, `bin/forge-mutante:860-861`) é controle do Forge, e o PR só acrescenta teste e mutante sobre ela.

## Achados

## Sondas

## Detalhe dos achados
Sem achado. O que foi lido e provado:
- O teste novo roda num repositório temporário próprio (`tempfile.TemporaryDirectory`, `tests/test_forge_mutante.py:1518`), sem rede nem escrita fora dele; rodado isolado: OK.
- Os dois trechos `de` dos mutantes existem uma vez cada (`bin/forge-mutante:501` e `:860-861`); a execução da spec mata os dois (M1 em 501, M2 em 860), então o teste prova a guarda nos dois modos do `--conferir` e na execução.
- O mutante M1 desliga a recusa de arquivo `tests/test_*.py` como alvo; o teste falharia se a guarda sumisse, o que fecha o caminho de um spec mutar o próprio teste para "matar" mutante falso.
- `bin/forge-mutante --conferir --base origin/develop` no head: rc=0, trecho da spec no lugar.
- A suíte inteira fica para o CI do PR #985 (head 988d7765); o parecer não a reroda.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Varredura de segredos não aplicável ao diff (só teste, spec e changelog, sem credencial); nenhuma ferramenta instalada.
