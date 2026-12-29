---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-brief-envio-do-parecer
commit: 769596dc86562e9b46810386c87d9ab2bc7e5d98
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: v052, linha de envio do parecer no brief igual à skill (E900.753, PR 1951)

## Achados
- A1 (recomendado) bin/forge-check:12712 · a prova `(push)` do brief de parecer ainda pede o remoto igual ao head local, e a linha nova manda parar no commit, sem push. Linha fora do diff, igual na develop, declarada no PR como corte 1C. Fechar o 1C logo em seguida.

## Sondas

## Parecer
**Aprovado.** A linha `- envio:` dos briefs de review, QA e segurança diz os mesmos passos da receita, na mesma ordem, e nenhuma conferência muda. O único achado é uma sobra fora do diff, já declarada pelo autor.

afrouxamento real: não. No `bin/forge-check` mudam dois textos (`ENVIO_DO_PARECER` e `ENVIO_LOCAL`), um comentário e o argumento `tipo=` que preenche o texto. Nenhuma função que confere ou recusa mudou, e nenhuma asserção saiu dos testes. O texto novo pede um passo a mais (publicar antes do commit) e mantém o veto a merge e a `--force`.

- ci: 769596dc86562e9b46810386c87d9ab2bc7e5d98 verde

Lido no `gh pr checks 1951`: as 10 partes da suíte, a instalação e a mutação da spec do diff verdes; pendentes só os dois que esperam o parecer e o rótulo.

### A linha contra a receita e contra a ferramenta

| Passo no brief | `envio-de-parecer.md` | O que a ferramenta faz (lido no código) |
|---|---|---|
| Gravar pelo Write em `.forge/pareceres/<pedido>/<tipo>.md` | item 2 | `recusa_do_publicar` exige esse caminho e a autoria registrada do papel |
| `<tipo>` por papel: `review`, `qa`, `revisao-seguranca` | item 2 | sai de `TIPO_DO_PORTAO`, os mesmos valores que o `publicar` compara com o frontmatter |
| Publicar antes do commit; se recusar, não commitar | item 2 | `cmd_parecer_publicar` devolve 1 sem gravar quando recusa o texto |
| Um commit só do parecer, uma ação por chamada | item 3 | `commit_da_copia` pede um commit só sobre o head do PR |
| Parar no commit e relatar a cópia | item 3 | quem envia é o `forge-enviar-pareceres` |
| `git push` só com parecer sozinho ou junção recusada | item 3 | não se aplica |
| `git pull --rebase origin <branch>` | item 4 | não se aplica |

- **Registro de achados recorrentes no commit:** a permissão vem de `skills/engineering-practices/SKILL.md` e de `skills/qa-testing/SKILL.md`. O aviso de que a junção recusa o commit com 2 arquivos confere: `commit_da_copia` só aceita um caminho no diff.
- **Código em outro repositório:** o brief diz que ali não se publica. Confere: sem PR aberto da branch, `pr_aberto` recusa.
- **Sobras:** nos agentes, nas skills, nas regras e no gerador não achei outro `git pull --rebase` sem `origin <branch>` como instrução ao revisor. A sobra que contradiz a linha nova é a do achado A1.

### O valor esperado trocado
Em `tests/test_trilha_forge_check.py`, `EnvioDoParecer.test_portao_manda_rebase_e_traz_o_id_do_pedido`, a troca é só do texto novo e o teste ficou **mais forte**: antes pedia `git pull --rebase` entre crases; agora pede o comando completo, com `origin` e a branch. As outras asserções do teste, entre elas o veto a merge e a `--force`, estão intactas.

### O que foi conferido
- `tests/test_brief_envio_do_parecer.py`, `tests/test_repo_codigo_brief.py` e `tests/test_brief_tamanho.py` no head: 44 testes verdes aqui.
- O brief gerado nos três papéis com o pedido de teste da suíte: uma linha de envio em cada, com o `<tipo>` certo.
- Teto do brief: segue em 10.000 caracteres, sem mudança no valor, e o teste passou a cobrir também QA e segurança.
- O teste novo compara os comandos do brief com o texto da skill: se um lado mudar sozinho, ele reprova.
- Tamanho por item: dentro do limite, com um comportamento só. O fragmento do changelog descreve o que mudou.

### Limites
- A junção com 2 arquivos e a recusa sem PR foram lidas no código, não executadas.
- O item foi feito por outra sessão do mesmo papel que assina este parecer; QA e segurança têm parecer próprio.
