---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-selo-confere-cobre
commit: 82060168704bd84ee7575aaac845395a785b45ae
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-11
---
# Review de segurança: v049 (o selo confere o Cobre, E1.1518)

Escopo: PR 1397, `conferir_cobre` em `bin/forge-check:10138` (chamada por `conferir_brief`), os testes de `tests/test_selo_confere_cobre.py`, os mutantes de `tests/mutantes/v049-selo-confere-cobre.json` (8) e `-2.json` (3) e o `Cobre:` acrescentado nos briefs de teste. A guarda foi lida no 3b2409ab. O delta 3b2409ab..82060168 (volta E1.1526) não toca `bin/` (`git diff --quiet 3b2409ab 82060168 -- bin`): só `tests/fixtures/brief/corte-completo.md` e `item-so-em-etapas.md` (ganham `Cobre: E1.1`), `tests/test_forge.py:6743` e o parecer de review.

- ci: 82060168704bd84ee7575aaac845395a785b45ae verde

Gatilhos: controle do Forge (selo do `brief selar`, conferência do brief).

## O que foi conferido
- Furo A1 dos ataques 298 (brief sem `Cobre:` selado ao trocar ou apagar o `Tipo:`): fechado. `bin/forge-check:10151-10152` reprova a falta do `Cobre:` quando o Tipo é código ou volta ou quando o Entregar cita etapa do papel do destino, qualquer que seja o `Tipo:`. A sonda local (S1 a S14, abaixo em prosa) foi rodada de novo no 82060168: as 14 variantes (Tipo `review`, `qa`, `Codigo` ou apagado; etapa citada como `(E1.1)`, `E1.1:`, `[E1.1]`, sem etapa, outra etapa do destino, etapa de outro papel, fora do pedido, item `E1`, com espaço, com texto) reprovam (rc=1).
- Forma (a) e forma (b) caem na mesma conferência (`conferir_cobre`, chamada uma vez por `conferir_brief`); a volta herda o `cobre_anterior` (`bin/forge-check:5646`).
- Testes antigos: só entrou a linha `Cobre:` (e o `cobre=""` dos dois casos do G1). O ajuste de `tests/test_forge.py:6743` troca o `replace` de `"...dev-exemplo\n\n"` (que deixou de casar com o `Cobre:` logo abaixo, mantendo a linha no cabeçalho) pelo `replace(..., "", 1)` da linha do destino; a asserção (rc 2 no caso "fora do cabeçalho") não mudou. Não é afrouxamento.
- Cada guarda tem mutante: 11 no total nas duas specs; o review (tech-lead, 3b2409ab) provou os reescritos e os três novos mortos; o delta não toca a guarda, então os mutantes continuam valendo.

## Achados

## Sondas

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. O caminho das sondas S15/S16 (Entregar em prosa sem ID e a etapa do destino listada no Fora do escopo sem marca: sela sem `Cobre:`) já foi às ideias como cartão, fora deste PR; não é regressão do PR. Ferramentas: leitura do delta e sonda local com a biblioteca padrão (`tests.test_selo_confere_cobre.Base`); sem suíte nem mutação (a suíte é a do CI citado). Varredores de segredo e SAST não estão no PATH desta estação (lacuna registrada); o delta não traz credencial nem dependência nova.
