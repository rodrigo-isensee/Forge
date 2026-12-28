---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-publicar-recusa-veredito-trocado
commit: e00b2d345c6189eddb9ff766ef2984101b9d64fe
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 1
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-28
---
# QA: v049, publicar recusa aprovar o commit já reprovado (PR 1890)

Reprovado: um reprovado com espaço ou tabulação sobrando na linha `branch:` é publicado e, depois, o mesmo commit é aprovado.

afrouxamento real: não. O diff só acrescenta uma recusa antes do comentário; não achei entrada que a base recusasse e agora passe. A falha abaixo é da recusa nova, que fica incompleta.

- ci: e00b2d345c6189eddb9ff766ef2984101b9d64fe verde

## Achados
- A1 (bloqueante) bin/forge_pareceres.py:521 · Reprovado com `branch:` com 2 espaços após os dois pontos, ou espaço/tab no fim, publica; o aprovado no mesmo commit sai com rc 0. O `frontmatter` não apara o valor (o forge-check apara) e o lê como outra branch. Falta teste.
- A2 (recomendado) bin/forge_pareceres.py:534 · Status anterior sem `description` nem `target_url` gera a recusa "já tem parecer-review `None` publicado (None)". A saída (commit novo) está certa, mas o leitor não sabe o que foi lido.

## Defeito A1
Dono: autor da entrega (tech-lead).

- Passos: publicar um `reprovado` com `branch:  <branch>` (2 espaços), `branch: <branch> ` ou `branch: <branch>` seguido de tab; depois publicar o `aprovado` normal no mesmo commit, pelo mesmo papel.
- Esperado: rc 1, recusa, nada gravado.
- Obtido: rc 0, `parecer publicado: parecer-review aprovado`; statuses do papel, do mais novo ao mais antigo: `success`, `failure`.
- Controle: com a linha limpa, e com `branch:<branch>` sem espaço, a recusa sai como esperado.
- Causa: `de_outra_branch` compara `frontmatter(corpo).get("branch")` sem aparar; o `ler_frontmatter` do forge-check apara, por isso o reprovado passa na conferência do arquivo e é publicado.
- Alcance: o status do papel volta a verde sem revisão nova. A conferência da entrega lê o campo aparado, então o `veredito_trocado` ainda deve pegar os dois pareceres commitados (lido no código, não executado).

## Critério → teste → resultado
O pedido não numera critérios `CA-n`; uso o objetivo do brief e o texto da E1.4197. Testes em `tests/test_forge_pareceres.py`.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Reprovado não vira aprovado no mesmo commit | `VereditoTrocado.test_reprovado_para_aprovado_nada_grava` e as bordas da classe | página 2, caixa da conta, status ilegível, comentário editado ou sem branch | passou |
| Idem, com `branch:` com espaço sobrando | sonda do QA com o `gh` falso | branco no valor | falhou (A1) |
| O revisor sempre pode reprovar | `test_aprovado_para_reprovado_publica`, `test_reprovado_publica_sem_ler_os_statuses` | leitura dos statuses que falha | passou |
| Mesmo veredito, outro papel, outra branch e commit novo seguem aceitos | `test_mesmo_veredito_republica`, `test_outra_branch_outro_tipo_ou_outra_conta_nao_trocam`, `test_commit_novo_muda_o_veredito` | outra conta | passou |
| Mensagem e rc pelo comando | `Comando.test_veredito_trocado_pelo_comando` | n/a | passou |

## Mensagens e códigos de saída (comando, `gh` falso)
| Caso | rc | Saída (depois de `parecer publicar:`) | O leitor sabe o que fazer? |
|---|---|---|---|
| aprovar e repetir o aprovado | 0 | publicado; agregado `pending` pelo QA que falta | sim |
| reprovar o commit aprovado | 0 | publicado; agregado passa a citar o papel como faltante | sim |
| aprovar o commit reprovado | 1 | "já tem parecer-review `reprovado` publicado (url) e não recebe `aprovado`: para aprovar, faça um commit novo e publique a nova revisão nele; já gravado: nada" | sim |
| aprovar com os statuses ilegíveis | 1 | "gh api --hostname saiu com 1: ; já gravado: nada" | em parte: diz que nada foi gravado, não manda tentar de novo |
| reprovar com os statuses ilegíveis | 1 | mesma falha do `gh`; "já gravado: o comentário no PR #7, pareceres pending, parecer-review failure" | sim: o reprovado vale e o agregado não fica verde |
| status anterior sem descrição nem url | 1 | "já tem parecer-review `None` publicado (None) ..." | a saída sim, o motivo não (A2) |

A mensagem do `gh` que falha vem do leitor comum do `gh`, fora deste diff; o texto do erro está vazio porque o falso não escreve no erro padrão.

## Cenários e resultado real
- Testes novos no head: `python3 -m unittest tests.test_forge_pareceres.VereditoTrocado tests.test_forge_pareceres.Comando.test_veredito_trocado_pelo_comando` rodou 15 testes, `OK`.
- Vermelho antes do verde: cópia do head com `bin/forge_pareceres.py` de `28756934c2ee1297a40d05eae43ea6ee6d75dcc9`, mesmos 15 testes: `FAILED (failures=17)`, contando os subtestes, com `Recusa not raised`. Rodado à mão, porque o `forge-testes --vermelho` roda o módulo inteiro e o brief limita aos testes novos.
- Mutação: job `mutação (specs do diff)` do CI, `base=28756934c2ee1297a40d05eae43ea6ee6d75dcc9`, spec `tests/mutantes/v049-publicar-veredito.json`: 9 de 9 morreram, 4 deles por erro do teste.
- Cobertura dos mutantes: `bin/forge-mutante --cobertura --base 28756934c2ee1297a40d05eae43ea6ee6d75dcc9` deu rc 0; as 5 linhas de condição mudadas têm mutante.
- CI no head: baterias, 10 partes da suíte e teto de pulados verdes; pendentes só `bateria (pareceres)`, a espera do parecer, a do rótulo e o agregado `pareceres`.
- Nenhuma publicação de prova no GitHub real. Acessibilidade e E2E: não se aplicam (sem tela).
