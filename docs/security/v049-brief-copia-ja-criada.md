---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-brief-copia-ja-criada
commit: 0e6da61307e2b41b9ebed6c9b16dc64fda11d62a
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-06
---
# Review de segurança: v049 (BRIEF-COPIA-JA-CRIADA, PR 1272, volta 1, E1.699)

Gatilhos: controle do Forge (`bin/forge-check`, `copia_ja_criada` e `copia_sugerida` com reuso, a cópia que o brief manda o agente usar).

- ci: 0e6da61307e2b41b9ebed6c9b16dc64fda11d62a com suíte 10/10, bateria, instalação, teto de pulados e catraca conferência verdes; pendentes só "bateria (espera parecer)" e "catraca (espera rótulo)"; `catraca` falha (falta o rótulo do dono).
- rodado aqui: as sondas S1 a S4 abaixo, importando `bin/forge-check` do head num HOME temporário (clones, worktree e link locais, sem rede); os testes novos `test_link_para_a_copia_de_outro_agente_nao_conta` e `test_clone_de_outro_origin_nao_conta` (2 OK).

## Leitura (delta)
- `forge-check parecer delta`: 80fb5492..0e6da613; no domínio só `bin/forge-check` (`origin_normal` nova e duas guardas em `copia_ja_criada`, `:11179-11198`); testes e specs de mutante fora do domínio.
- `origin_normal` roda pelo `git()` único (GIT_NEUTRO, sem transporte): o `remote get-url` na pasta candidata não executa nada dela.
- Sem origin na raiz ou na candidata: None, e a guarda recusa (falha fechada); URL do mesmo repositório escrita de outro jeito (outro protocolo) só recusa, nunca aceita.

## Achados anteriores
- A1 (link aceito): corrigido em `bin/forge-check:11190` (`os.path.islink`), S1 de novo dá `-2`.
- A2 (outro origin): corrigido em `bin/forge-check:11192-11194`, S2 de novo dá `-2`.

## Achados
- A3 (bloqueante) bin/forge-check:11195 · explorável: S3 · A guarda do A1 só pega o link de arquivo: pasta com `.git` (gitfile) para o .git de outro agente, ou worktree do clone dele (S4), passa como já criada e o commit do papel cai no repositório e na ref do outro agente.

## Sondas
- S1 · `ln -s wt/x-developer wt/x-qa-engineer`; `copia_sugerida(proj, "melhoria/x", "qa-engineer", True)` · espera: x-qa-engineer-2 · obtido: x-qa-engineer-2
- S2 · `git clone -b melhoria/x <outro-repo> wt/x-devops-engineer`; `copia_sugerida(..., "devops-engineer", True)` · espera: x-devops-engineer-2 · obtido: x-devops-engineer-2
- S3 · pasta wt/x-architect com `.git` = `gitdir: wt/x-developer/.git` e os arquivos da árvore; `copia_sugerida(..., "architect", True)` · espera: x-architect-2 · obtido: x-architect
- S4 · `git -C wt/x-developer worktree add wt/x-designer melhoria/x` (developer em --detach); `copia_sugerida(..., "designer", True)` · espera: x-designer-2 · obtido: x-designer

## Detalhe dos achados
**A3.** Evidência: `bin/forge-check:11195-11196` compara o topo com o caminho, o que a gitfile e a worktree satisfazem; nada confere de qual repositório é o `.git` da candidata. Caminho de ataque: o mesmo do A1 (agente local com escrita em `wt/`, por erro ou injeção de prompt) troca o `ln -s` por uma pasta com `.git` em texto apontando para a cópia de outro agente (S3), ou por uma worktree tirada do clone dele (S4); o brief seguinte do papel diz "cópia só sua (já criada) ... trabalhe nela" e os commits do agente vão aos objetos e à ref do outro, contornando CLONE-NOME-UNICO de novo. Corpus de legítimos: clone próprio e worktree do repositório do pedido seguem aceitos (caso de controle da sonda, clone do mesmo origin: aceito). Severidade: média (a mesma do A1; esta é a forma git do link). Correção mínima: em `copia_ja_criada`, exigir que `realpath(git rev-parse --git-common-dir)` da candidata seja `realpath(<caminho>/.git)` (clone próprio) ou o `--git-common-dir` da `raiz` (worktree do repositório do pedido); qualquer outro não conta. Testes com S3 e S4. Esforço: P. Dono: developer (autor do PR).

Outros jeitos lidos ou testados que não passam: link (S1), outro origin (S2), outra branch, pasta comum dentro de outro repositório (topo), cópia suja. Com a correção do A3, não vejo outro caminho que dê a cópia de outro agente por já criada sem que o atacante já precise poder escrever nela direto.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do delta e sondas em Python da biblioteca padrão; nenhuma varredura externa (o delta não toca dependência, workflow nem segredo).
