---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-varrer-enviadas
commit: ae59b7f13c4f11c48b2e7901bb9db213d397a3a9
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-15
---
# Review: v049, forge-copia varrer --enviadas (PR #1500, COPIA-LEVE-DISCO C10, E1.2247; review E1.2328)

Revisor: instância do tech-lead diferente da autora, em cópia própria (`forge-copia clone --revisao`) no head `ae59b7f1`, que é a junção da develop (E1.2323) sobre o commit da entrega `2ccec900`. Diff contra a base: 11 arquivos, +756/-26; código em `bin/forge-copia` (cerca de 100 linhas, dentro do teto H1), o resto é teste, specs de mutante e o fragmento do changelog.

## Achados
- A1 (recomendado) bin/forge-copia:990 · A ajuda diz "solta também", mas com --enviadas o critério troca o fim do item (linha 459): a cópia de item mesclado por squash e ramo apagado sai no --apagar e fica no --apagar --enviadas. Alinhar o texto, e o C10b (troca da flag no fechar) precisa decidir se soma os dois critérios.

## Parecer
**Aprovado.** O corte faz o que o C10 do desenho pede (`docs/arquitetura/copia-leve-disco.md`, linhas do C10 e da D3 = 4b): `varrer --enviadas --seco|--apagar`, à mão, com o critério do `limpar_wt.py` e as travas do `--apagar`.

- **Critério:** HEAD, branches locais (só no clone; na worktree são do principal) e reflog do HEAD contra os shas do `ls-remote --heads` de agora, por `rev-list --ignore-missing ... --not <vivos>`; a ref remota velha e a base de objetos não contam (E1.2177). Vivo que a cópia não tem não solta nada; lista de vivos vazia segura toda cópia. Falha do reflog ou do rev-list segura a cópia.
- **PR aberto:** pela branch, pelo sha do HEAD ou pelo nome da cópia (8 caracteres ou mais); `promocao*` fica. Mais conservador que o necessário, na direção segura.
- **Falha fechada:** `ls-remote` ou `gh pr list` com rc diferente de zero, ou saída fora do formato, aborta o varrer inteiro com rc 2 antes da trava e do lixo, sem apagar nada.
- **Registro:** a linha `enviadas` com caminho e sha do HEAD vai ao `limpeza.jsonl` antes de apagar, com `O_NOFOLLOW` e 0600; sem gravar, a cópia fica (no clone, volta ao nome pelo mesmo caminho do A5). A ordem "grava antes" pode deixar uma linha de worktree que o `worktree remove` recusou depois; é o lado seguro para o oráculo do "reabre se" do dono (alarme a mais, nunca perda calada).
- **Releitura (A1/A5 do --apagar):** a `conferida()` passou a devolver par e repete o `enviada()` pela sombra, antes do remove e depois do rename; todos os chamadores foram atualizados (busca por `conferida(` no arquivo: 3 usos).
- **Sem --enviadas o varrer não muda** (teste `test_sem_enviadas_o_varrer_segue_igual_e_sem_registro`), e `--enviadas` fora do `varrer` é recusado.
- **Testes:** classe `Enviadas` com 13 casos, gh e origin falsos, sem `GH_TOKEN` herdado e `XDG_STATE_HOME` temporário (AR-4); o falso do gh casa o argv exato do script (item 12 do checklist). Rodei a classe nova na cópia: `Ran 13 tests in 14.922s`, `OK`.
- **Mutantes:** 40 mutantes em 5 specs novas (uma linha de guarda por mutante, cada disjunção das guardas novas com o seu) e 3 specs realinhadas ao `de` novo, sem mudar o `para` de sentido. Pela decisão do dono de 15/12 09:32 (exceção única do 1499 e do 1500), a prova de mutação é o job do CI: os 8 jobs `mutação (specs do diff)` estão verdes no `ae59b7f1`; não rodei mutação local.
- **Fora do escopo deste corte:** o gatilho de fechar (C10b), a credencial do origin privado (C4) e a segurança do `ls-remote` e do `gh` fora do sandbox, que ficam com o `security-engineer` e o `devops-engineer` (`R-SEGURANCA`).
- Commits: um `feat(copia)` com a mensagem do desenho e o merge da develop (E1.2323), sem mudança de patch.

- ci: ae59b7f13c4f11c48b2e7901bb9db213d397a3a9 verde
`gh pr checks 1500`: 30 pass (suíte 10/10, 8 jobs de mutação, instalação, catraca), 5 skipping de push na develop; só `bateria (espera parecer)` pendente, que espera este parecer.
