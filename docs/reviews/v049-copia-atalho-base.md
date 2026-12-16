---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-atalho-base
commit: 82f495fb9379741012af9253a521e06ddad3e24d
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-16
---
# Review: v049-copia-atalho-base (PR 1556, E1.2529, revalidação)

## Sondas

## Parecer
Aprovado. Revalidação só do delta `b9962b06..82f495fb` (o commit de código 82f495fb; ad058517 e os anteriores dele são pareceres), lido por `forge-check parecer delta`: `scripts/jarvis`, `tests/mutantes/v049-copia-leve-c4-3.json` e `tests/test_jarvis_base_abertura.py`. Fora do delta nada foi relido; o A2 do parecer anterior (recomendado, `bin/forge-copia:1113`, linha anterior ao PR) segue como cartão.

- A1 anterior resolvido: `scripts/jarvis:89` passa a dizer "não foi escrito" só quando o registro não existe (`[ -e "$registro" ]`); registro existente e vazio cai no padrão do `${ultima:-...}`, "sem saída no registro ..., que ficou vazio". Com registro escrito, a última linha segue como antes. Os dois ramos têm teste de comportamento: o novo `test_registro_escrito_e_vazio_nao_diz_que_nao_foi_escrito` (stub que falha sem imprimir, confere o registro vazio no disco e o texto do aviso) e o já existente do registro que não se escreve (estado sem escrita).
- Guarda do delta com um mutante por ramo em `tests/mutantes/v049-copia-leve-c4-3.json`: a troca da condição por `false` (o vazio diria "não foi escrito") e por `true` (o inexistente diria "ficou vazio"), cada uma presa ao teste do seu ramo.
- O stub ganhou `STUB_COPIA_MUDA` só para calar a saída; os testes antigos não o usam e não mudam.

Ferramentas, rodadas na cópia: `shellcheck scripts/jarvis` limpo; `python3 -m unittest tests.test_jarvis_base_abertura`, 19 testes OK; `bin/forge-mutante --cobertura --base b9962b06`: `scripts/jarvis:89` coberta pelos dois mutantes da spec nova. `bin/forge-mutante` da spec recusou por carga da máquina (load no teto); apliquei as duas trocas à mão, uma por vez, e rodei o teste declarado de cada uma: as duas morreram, e a cópia voltou limpa. O CI do head também roda essa spec (job `mutação (specs do diff)` da `v049-copia-leve-c4-3.json`, verde).

Regras de leitura: comentário cita a origem; nomes claros; sem duplicação. Teto H1: o delta soma 2 linhas de código; o item segue abaixo de 150. Commit em Conventional Commits.

CI: run 49770094816 e catraca 49770094948, `headSha` 82f495fb, concluídos e verdes, `bateria (pareceres)` incluída.

- ci: 82f495fb9379741012af9253a521e06ddad3e24d verde
