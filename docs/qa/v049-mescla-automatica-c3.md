---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-mescla-automatica-c3
commit: 8f759d1d8c85a6f77a6776693370bbeb564b4ad7
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-20
---
# QA: v049-mescla-automatica-c3 (E1.2773, PR 1586, revalidação da volta 4)

afrouxamento real: não (a volta só aperta o `--disparo`: passa a escolher o parecer pelo `validar_documento` do `forge-check` e a parar nos divergentes; nada sai, e sem a opção nada muda).

Revalidação só do delta de `3bece30f28e49284e6676ef7c22849b6c97119c8` a `8f759d1d8c85a6f77a6776693370bbeb564b4ad7` (`forge-check parecer delta`: `bin/forge-fechar` e `tests/test_fechar_automatico.py`). O A1 da volta 3 (e o A5 da segurança) está fechado: `contrato: 0` e arquivo sem frontmatter não contam mais, como no `forge-check pr`; o `pareceres_divergentes` do próprio forge-check passa a parar o `--disparo` (FC-PR-PARECER-FORJADO), sem reimplementar a regra.

- ci: 8f759d1d8c85a6f77a6776693370bbeb564b4ad7 verde

## Critério → teste → resultado
| Critério (RB5 / CA8, CA9, volta 4) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Parecer `contrato: 0` mais novo não vence o vigente com aceite do dono | `test_aprovado_contrato_zero_mais_novo_nao_vence_o_vigente_com_aceite_do_dono` | contrato 0, mais novo por data | passa |
| Pareceres divergentes da mesma branch e pedido param | `test_pareceres_divergentes_da_mesma_branch_param_como_o_forge_check_pr` | aprovado e reprovado na mesma pasta | passa |
| Escolha por branch, pedido, o mais novo, sem frontmatter, aceite, bug médio ou baixo, raiz da pasta, CRLF (volta 2 e 3) | os testes anteriores, inalterados | ver pareceres anteriores | passa |

## Evidência
- Módulo à mão no head: `python3 -m unittest tests.test_fechar_automatico`: 63 testes, OK. `shellcheck bin/forge-fechar`: sem aviso.
- Vermelho antes do verde: `bin/forge-testes --vermelho 3bece30f28e49284e6676ef7c22849b6c97119c8 --modulos test_fechar_automatico`, saída 0: `contagem: não prova (passa na base)=61; prova (asserção)=2` (os dois testes novos).
- Mutantes: sem mutante declarado novo para as duas guardas; isso não reprova aqui porque não é pedido de controle com spec nova obrigatória no delta e as duas guardas foram provadas à mão por mim, em cópia descartável (o `forge-mutante` recusa spec fora do commit). Q1 (`validar_documento` trocado por `ler_frontmatter`): morreu em `test_aprovado_contrato_zero_...`. Q2 (`pareceres_divergentes` desligado): morreu em `test_pareceres_divergentes_...`. Q3 (o `die` do divergente trocado por `echo`): morreu no mesmo teste. Recomendo ao autor declarar Q1 a Q3 na spec na próxima rodada (não bloqueia).
- CI: `gh pr checks 1586`: suíte 1/10 a 10/10, instalação, mutação das duas specs, teto de pulados, catraca (conferência), bateria (passos, pareceres, python 3.14, verificações longas) todos verdes; só `bateria (espera parecer)` pendente, que espera o parecer. O head do PR avançou depois só com o parecer de segurança (docs/security/).
- Janela de carga: não aplicável (não é teste de velocidade nem E2E).
