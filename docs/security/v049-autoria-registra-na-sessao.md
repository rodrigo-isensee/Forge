---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-autoria-registra-na-sessao
commit: c5ee551f6d464c901210823086d7d540848947eb
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-13
---
# Review de segurança: v049 (PR 1443, E1.1845)

Escopo: `clone_liberado` em `hooks/conformidade.py:4545-4556` (E1.1816), que passa a aceitar a worktree posta em filho direto da área cujo diretório comum é o `.git` pasta de um clone filho direto da área, com o `origin` da sessão. Resto do diff: testes, mutantes, a lista de módulos de `bin/forge-testes` e o fragmento de changelog, sem superfície nova.

Contagem por severidade: crítica 0 · alta 0 · média 0 · baixa 0 · informativa 1.

- ci: c5ee551f6d464c901210823086d7d540848947eb verde

## Gatilhos
Gatilhos: hook de controle (conformidade, registro de autoria dos pareceres; M9.1, M9.2, PR-3b).

## Achados

## Sondas

## Detalhe dos achados
Ataques do brief, um por um, contra o head (sondas no temporário, pelo mesmo arnês de `tests/test_autoria_na_sessao.py`; nenhuma gravou `autoria.jsonl` em lugar algum, e o caso legítimo do módulo segue registrando):

1. **Escape por `origin` parecido ou clone fora da área.** Clone na área com `origin` igual ao da sessão mais barra final, em maiúsculas, sem `.git`, com `.git` a mais, com espaço e sufixo, com usuário na URL e com ponto no host: a worktree dele em `wt/` não registra (`origin_do_disco` compara o texto exato, `hooks/conformidade.py:4555-4556`). Clone fora da área aberto por link em `wt/link` com a worktree criada por ele: não registra (`diretorio_comum` devolve o comum pelo caminho real, e `comum.parent.parent != area` recusa em `hooks/conformidade.py:4553`). Recusado.
2. **Link ou `..` em topo ou comum.** Worktree do clone legítimo posta fora e exposta por link em `wt/<n>-tech-lead`, e o caminho com `..` saindo da área: não registra (`real` é o caminho real, `hooks/conformidade.py:4549,4551`). Clone em `wt/c4` cujo `.git` é link para o `.git` de um clone fora, com a worktree apontando por ele: não registra (`.git` link devolve None em `hooks/_comum.py:177-178`; o comum real cai fora da área). `commondir` da worktree reescrito para outro clone da área: não registra (a ida e a volta não fecham em `hooks/_comum.py:193`). Recusado.
3. **Raiz da sessão e worktrees dela (P3).** Sessão posta como filho da área e uma worktree dela também em `wt/`: nenhuma registra (mesmo comum da sessão, `hooks/conformidade.py:4539-4540`, e o `continue` de `so_clone`); o caso fora da área segue no teste existente `test_autoria_sessao_do_forge_raiz_e_worktree_sem_registro`. Mantido.
4. **Autoria forjada por clone de outro papel ou branch.** O `qa-engineer` gravando na worktree `*-tech-lead` de um clone `*-qa-engineer`: o PreToolUse recusa; o PostToolUse forçado grava só o papel real (`qa`), e o `publicar` do parecer de review dali recusa. O registro leva o papel de quem escreve, nunca o da cópia, então clone ou branch de outro papel não transfere autoria. Diretório comum divergente: item 2. Recusado.

Informativa (sem caminho de ataque, fora do bloco): as formas de `origin` parecido, o link e o `commondir` divergente não têm teste próprio para a worktree em `tests/test_autoria_na_sessao.py`; o código é o mesmo de `origin_do_disco` e `diretorio_comum`, já cobertos para o clone em `tests/test_autoria_clone.py`. Cartão opcional ao `qa-engineer`; não volta ao autor.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. A fronteira de confiança é a mesma do PR-3b: quem escreve num filho da área já podia criar ali um clone com o `origin` da sessão; a worktree não amplia isso. Ferramentas: leitura estática e sondas locais em temporário; gitleaks, semgrep, osv-scanner, zizmor e actionlint ausentes no PATH (lacuna registrada; a varredura de segredos roda no CI).
