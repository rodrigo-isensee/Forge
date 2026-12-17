---
tipo: review
contrato: 1
pedido: release-0.50.2
branch: melhoria/marca-0.50.2
commit: 294ba50eaa5db520dcbe060e3c27eddb73a1d19f
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-17
---
# Review: release-0.50.2, leva da 0.50.2 contra a main (E2.1)

## Escopo lido
- Commit revisado: 294ba50e, head do PR 1575 (marca da 0.50.2, em rascunho, base `develop`), o `Revisar-sha` do brief. Instância que não é a autora da marca, numa cópia própria (`forge-copia clone --revisao`).
- Intervalo `origin/main..294ba50e` (a `main` em 0.50.1): os merges dos PRs 1563, 1564, 1566, 1567, 1568, 1569 e 1570 (os 7 itens já na `develop` antes da ordem do dono de 17/12 11:50), o do 1574 (c047b2b4, o Base-sha) e os dois commits da marca (0bdc7d16: versão, `CHANGELOG.md` e fragmentos; 294ba50e: `tests/pesos-d4.json` regerado). Nada de fora da lista entra.
- Código fora de `tests/` e `docs/`: `bin/forge-check` (+199 -27), `bin/forge-contador` (+84), `.github/workflows/ci.yml` (nome do agregador), os dois manifestos (0.50.1 para 0.50.2) e o `CHANGELOG.md`. Lidos por inteiro no diff contra a `main`. Os testes e mutantes de cada item foram julgados no portão dele; aqui, o conjunto e a marca.

## Checklist
1. Escopo: 8 PRs, 7 fragmentos juntados em 7 entradas da seção `[0.50.2]` (o 1567 é só pareceres, sem fragmento); `changelog.d/` só com o `README.md`; 0.50.2 nos dois manifestos.
2. Regras: `tests/config.json` não muda; nenhum `--no-verify` nem `--force`; nada que custe dinheiro (`R-CUSTO`). O `ci.yml` tem parecer do devops (E2.3) e os controles, da segurança (E2.4): cito, sem refazer.
3. Consistência: os quatro itens no `bin/forge-check` (1566 fala citada, 1568 bug do QA sem conferida, 1570 AQ-5 no PR só de pareceres, 1574 `--codigo-em` no selo) mexem em funções disjuntas; o 1574 reaproveita `repositorio_do_brief` (selo) e `montar_brief` (gerar) pelo mesmo `prefixo_da_base`, sem duplicar.
4. Erros: as guardas novas falham fechadas (git que falha não vale em `pr_so_de_pareceres`, `bug_do_qa_sem_conferida` e no ramo `no_codigo` de `shas_fora_da_base`); `repositorio_conferido` devolve motivo e o selo não cai nos shas da raiz.
7. Testes: `test_selo_repositorio` (o do 1574, com os casos do critério do dono) rodado nesta cópia: 70 testes, OK.
9. Commits da marca: mensagens no padrão; o 294ba50e quebra a suíte (A1).

## Regras afrouxadas da leva
Rótulo `afrouxa-regra` lido por `gh pr view` em cada PR: 1563, 1566, 1568, 1570 e 1574; sem rótulo: 1564, 1567, 1569 (e o 1575). A última coluna é a leitura desta E2.1 do diff de cada item contra a `main`.

| PR | Controle tocado | Rótulo | afrouxamento real | Motivo (lido no diff) |
|---|---|---|---|---|
| #1563 | `.github/workflows/ci.yml` (agregador) | sim | não | aperta: o nome exato `bateria` (o do ruleset) só sai de rodada de `pull_request`; fora dela, `bateria (fora de PR)`, que nada exige |
| #1564 | `bin/forge-contador` (`--inicio`) | não | não | medida nova, só leitura; nenhuma regra nem recusa mudou |
| #1566 | `bin/forge-check` (`decisoes_cobradas`) | sim | não | o caminho da fala nunca foi registro de decisões (`REGISTRO_VALIDO` não casa subpasta): era falso positivo; toda linha `DECISÃO DO DONO` segue cobrada, e a fala com erro de digitação sai `(ausente)` |
| #1567 | nenhum (só pareceres da 0.50.1) | não | não | só `docs/` |
| #1568 | `bin/forge-check` (`entrega`) | sim | não | aceite novo só para o registro de bug do QA sem conferida, cada commit ancorado num Revisar-sha selado de QA fora da base, com a barreira do autor da volta (E50.6) mantida; nada antes aceito ficou mais frouxo |
| #1569 | só testes da catraca | não | não | testes e fixtures; a catraca não muda |
| #1570 | `bin/forge-check` (AQ-5 em `veredito_do_parecer`) | sim | sim | o AQ-5 passa a aceitar `commit:` de commit só de parecer, antes recusado, no PR sem commit de código desde o merge-base; efeito limitado: R..X só traz pareceres do PR, o código de X é o de R e o `commit_vale` segue; decidido pelo dono (17/12 11:48, opção b) |
| #1574 | `bin/forge-check` (selo e `brief gerar --codigo-em`) | sim | não | critério do dono conferido no diff e nos testes: sha só no código sela (ramo `no_codigo`, ancestral do Base-sha ou da branch no código), inexistente nos dois segue recusado, nenhum sha aceito sem `e_ancestral`, que falha para o inexistente; acrescenta recusas (origin igual ao do controle, `Repositório:` diferente do declarado no pedido) |

afrouxamento real: sim, só no #1570 (AQ-5 no PR só de pareceres), decidido pelo dono e sem código que escape do parecer; nos outros sete, afrouxamento real: não. O rótulo do PR da `main` cabe pelo #1570.

## Achados
- A1 (bloqueante) tests/pesos-d4.json:227 · o 294ba50e regrava test_forge_mutante com 235.6 s (era 163.6), acima do limite de 225 s de tests/test_pesos_teto.py:31; a parte 2/10 da suíte do PR 1575 falha nisso. Dividir o módulo (ou chave módulo.Classe) e regravar os pesos.

## Sondas
- S1 · python3 -I -m unittest discover -s tests -t tests -p test_pesos_teto.py no 294ba50e · espera: OK · obtido: FAILED (failures=1), test_forge_mutante pesa 235.6 s, acima de 225 s; com o pesos-d4.json do c047b2b4, OK

## Parecer
Reprovado. O código da leva faz o que os 8 itens pediram e a tabela acima responde ao rótulo: um afrouxamento real (#1570, AQ-5, com decisão do dono), os demais não. O que reprova é a marca: o commit de pesos 294ba50e põe o módulo `test_forge_mutante` acima de 25% do teto do job, e a suíte do PR 1575 fica vermelha (A1, defeito provado, `R-REVIEW`). A correção é da autora da marca; na volta, leio só o delta.

CI do 294ba50e (`gh pr checks 1575`, run 50118478715): `suíte (python 3.12, parte 2/10)` em fail (anotação `tests/test_pesos_teto.py:31`) e o agregador `bateria` em fail; as outras partes da suíte, instalação, mutação, catraca e verificações em pass. Sem CI verde, nenhuma linha `ci:`.
