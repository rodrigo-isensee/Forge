---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-entrega-pedido-revisar-sha
commit: 895f0bc6e5ea9e2bab43668ad662e9093f387b78
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-17
---
# Review de segurança: v049 (PR 1568, registro de bug do QA sem conferida, E1.2632)

Escopo: o diff `0984fc3e..895f0bc6` em `bin/forge-check` (`bug_do_qa_sem_conferida`, `parecer_de_qa_sobre` e o ramo novo em `linhas_de_entrega`), os testes `BugDoQaSemConferida` em `tests/test_forge.py`, as duas specs de `tests/mutantes/v049-entrega-pedido-revisar-sha*.json` e o fragmento do changelog. Conferi contra os ataques A1-A19 da lista `sec-0502-entrega-revisar`.

Gatilhos: controle do Forge (conferência da entrega em `bin/forge-check`)

Veredito: o código fecha os 19 ataques. Ele segue o desenho pedido: a regra vale por commit, nunca pelo "último" Revisar-sha, e o Revisar-sha não vira o Desde.
- A1, A2, A3, A18: `bin/forge-check:4500-4503` passa `revisados_selados(..., "qa")`. Essa função só lê os `briefs_selados`, ou seja, os que têm selo sha256 no Histórico, e filtra por `Branch:`, `Etapa: qa`, `Agente destino: forge:qa-engineer` e `mesmo_pedido`. Testes: `test_brief_de_outra_branch_nao_ancora`, `test_brief_de_outro_pedido_nao_ancora`, `test_brief_de_review_ou_seguranca_nao_ancora` e `test_brief_nao_selado_ou_adulterado_nao_ancora`.
- A4, A6, A11: `bin/forge-check:4212-4213` exige `commit:` dentro das âncoras e ancestral do próprio commit do registro. Um commit órfão ou um sha40 que não existe falha fechado. Testes: `test_revisar_sha_fora_da_ancestralidade_nao_ancora` e `test_registro_criado_antes_do_revisar_sha_recusa`.
- A5: `bin/forge-check:4194` usa `ja_na_base` com Base-sha e `origin/<base>`. Reescrever a ref só tira âncoras, então o erro fica do lado da recusa. Teste: `test_revisar_sha_na_base_nao_ancora`.
- A7, A16: o caso real (R1 < bug1 < R2 < bug2 < R3) é aceito, e o código anterior a R1 continua no escopo. `commits:` conta desde o Base-sha. Teste: `test_caso_real_pr_1566_dois_commits_sobre_revisar_sha_diferentes`.
- A8, A9, A12: o commit tem de passar por `commit_so_de_parecer` (só `docs/qa/`, fora dos aceites) e por `parecer_de_qa_sobre` (parecer na raiz de `docs/qa/` com `tipo`, `branch`, `pedido` e veredito). O parecer que vem junto continua julgado no ramo dele. Testes: `test_commit_sem_o_parecer_de_qa_certo_recusa`, `test_parecer_com_frontmatter_de_outro_tipo_branch_pedido_ou_veredito_recusa`, `test_commit_misto_com_codigo_recusa` e `test_frontmatter_no_proprio_registro_nao_e_o_parecer`.
- A10: `bin/forge-check:4195` usa `--full-history`. O merge só passa quando o blob é o de um pai, e o commit do ramo lateral entra na regra. Testes: `test_ramo_lateral_escondido_por_merge_recusa` e `test_merge_sem_resolucao_a_mao_passa_e_lateral_conferido`.
- A13, A14: `bin/forge-check:4192` exige `100644 blob` no head, por `--literal-pathspecs`. Teste: `test_registro_apagado_ou_symlink_recusa`.
- A15: o prefixo exato e `com_controle` foram mantidos. Testes: `test_pasta_parecida_recusa` e `test_nome_com_controle_recusa`.
- A17: o tratamento do `--desde` não mudou. Teste: `test_forma_posicional_segue_recusando_desde_nao_selado`.
- A19: `bin/forge-check:4190-4191` aplica a barreira do E50.6, igual à de `bug_do_qa_na_volta`. Testes: `test_qa_autor_da_volta_sem_parecer_conferido_recusa` e `test_barreira_do_autor_da_volta_e_registro_sem_commit`.
- Mutantes: as duas specs cobrem cada operando das guardas: o tipo de arquivo, `ja_na_base`, `--full-history`, `all` contra `any`, `bool(shas)`, o teste de merge (`> 2`) e cada campo do frontmatter. O CI as matou nos jobs "mutação (specs do diff)".

## Achados

## Sondas

## Detalhe dos achados
Sem achados.

Rodei `python3 -m unittest tests.test_forge.BugDoQaSemConferida` no head `895f0bc6`: 21 testes OK em 38 s. O CI do head (rodada 50043966058) está verde: suíte 1-10/10, instalação, mutação das duas specs, verificações longas e catraca (conferência). Faltam só `bateria (espera parecer)` e `catraca (espera rótulo)`.

Resíduos lidos, nenhum explorável:
- Um autor que forja também o parecer de QA no mesmo commit passa. Para gravar em `docs/qa/`, ele teria de contornar o hook pelo índice. Esse resíduo já está na trilha E63 (cartão CONFORMIDADE-ESCRITA-NO-INDICE), e o código não o piora.
- Um merge que traz de volta, pelo blob de um pai, uma versão do registro que já existiu na história da base passa pela regra do merge. Essa versão já foi revisada quando entrou na base, e o autor não ganha escrita nova.

## Riscos aceitos e ferramentas
Nenhum risco aceito. A revisão foi estática e só rodei os testes locais. O diff não toca dependência, workflow nem segredo, então não rodei varreduras de segredo nem de dependências.
