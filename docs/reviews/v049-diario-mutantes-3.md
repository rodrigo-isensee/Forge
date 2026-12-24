---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-diario-mutantes-3
commit: 61bb91060940298e478ba910a4658c7d8d06361b
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v049 (PR 1719, conferência diária de mutantes, terceiro conserto, E1.3878)

1ª rodada, diff inteiro lido contra a base 45234fbe: `tests/test_ci_workflow.py`, `tests/test_catraca.py` e o fragmento do changelog. Nenhum código de produto e nenhuma spec de mutante muda.

## Achados
- A1 (recomendado) tests/test_ci_workflow.py:158 · os casos fixam `JOBS[:10]` e `JOBS[10]`; se a suíte mudar de número de jobs, eles voltam a ficar longe do limiar sem nenhum teste avisar, a mesma causa deste conserto. Derivar o corte do tamanho da lista de jobs da suíte evita a repetição.

## Sondas

## Parecer
Aprovado. Os quatro mutantes caem com o teste que a spec cita, cada um pelo motivo que a guarda descreve.

- ci: 61bb91060940298e478ba910a4658c7d8d06361b verde

afrouxamento real: não. Só testes mudam; o caso antigo da catraca continua, e os casos trocados no reaproveitamento cobrem as mesmas situações, agora a um job do limiar.

### Os quatro mutantes
Conferidos por leitura da guarda, da troca da spec e dos dados do teste. O reaproveitamento só vale com exatamente 11 jobs (`.github/workflows/ci.yml:305`); a lista do teste tem as 10 partes, o teto de pulados e um job alheio, que não conta.

| Guarda | Sem a troca | Com a troca | Por que cai |
|---|---|---|---|
| `scripts/ci-reaproveita.py:26`, só job em success conta | 10 partes boas e o teto com falha: conta 10, não reaproveita | conta 11, reaproveita | o caso do teto com falha espera `provada=false` |
| `scripts/ci-reaproveita.py:26`, job repetido conta uma vez | 10 partes boas e a primeira de novo: conta 10 | a lista sem o conjunto conta 11, reaproveita | o caso do repetido espera `provada=false` |
| `scripts/ci-reaproveita.py:12`, só o teto do 3.12 conta | 10 partes boas e o teto do 3.14: conta 10 | o padrão frouxo aceita o 3.14 e conta 11 | o caso do teto do 3.14 espera `provada=false` |
| `tests/catraca.py:2814`, a espera exige o título que declara o afrouxamento | limite de linhas subido, título sem marca: segue até o código 1 | entra na espera e sai com o código dela | o teste espera código 1 e nenhuma linha de espera |

Na catraca, o caso novo chega mesmo à decisão. O título sem marca declara só R-CONFORMIDADE, a regra da subida do limite (`tests/catraca.py:299`), então ela não é barrada como não declarada. A violação não é de arquivo protegido, o PR responde e não há rótulo. O caso antigo, da troca de dono, viola uma regra não declarada e para antes; por isso não alcançava a linha.

### O que rodei e o que não rodei
- Os dois testes alterados, sem troca nenhuma: 2 verdes.
- Não apliquei os mutantes: a mutação fica no CI. A execução deles, com queda nos quatro, está relatada no parecer de segurança (`docs/security/v049-diario-mutantes-3.md`). Como as specs não mudam no PR, quem confirma pela ferramenta oficial é a rodada diária, como o PR declara.
- CI do commit revisado, lido pela API: suíte 1 a 10, teto de pulados, instalação, catraca, mutação e baterias concluídos e verdes.
