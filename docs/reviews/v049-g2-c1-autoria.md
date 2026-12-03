---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-g2-c1-autoria
commit: 300ad7e8312c94bbb4f71ed0580608b1cf796730
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-03
---
# Review: v049 (melhoria/v049-g2-c1-autoria, #1161, E1.24)

1.ª rodada, instância diferente da autora. Diff `88c4886e..300ad7e8`: 4 commits, 6 arquivos (+129 −1); código só em `hooks/conformidade.py` (+14), dentro do teto H1, um comportamento (M9.2, C1 do G2).

- ci: 300ad7e8312c94bbb4f71ed0580608b1cf796730 verde (`gh pr checks 1161`: suíte 1/10 a 10/10, instalação, passos, verificações longas, python 3.14, teto de pulados, árvore já provada e catraca (conferência) em `pass`; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam o parecer e o rótulo).
- Mutantes declarados (`tests/mutantes/v049-g2-c1-autoria.json`, 6, um por linha de guarda): `bin/forge-mutante --processos 1` no 300ad7e8, com carga < 8: M1 a M6 morreram.
- Suíte inteira não rodada aqui (trabalho leve, ordem do dono 03/12); o teste novo roda no CI (parte da suíte) e nas sondas abaixo, pela classe `PeloTerminalNoForge` do próprio teste.

## A2 da segurança do #1159: diretório acima e hard link
Sondado no hook do 300ad7e8, sessão do Forge (a classe do teste novo, `PeloTerminalNoForge`):
- **Diretório acima: não coberto.** `autoria_a_mao` só olha o alvo como o próprio `autoria.jsonl` ou como a pasta `run/`. Copiar uma pasta `run/` para dentro de `.forge/` (o alvo é `.forge`) passa e troca o registro inteiro: `cp -r falso/run .forge/`, `cp -r falso/run .forge`, `cp -rT falso/ .forge/`, `cp -r falso/.forge .`, `rsync -a falso/ .forge/` e `rsync -a falso/run .forge/` saem com rc 0. Pela mesma lógica do código, o recuo `<diretório comum do git>/forge/` como alvo também escaparia (não sondado). O Write com `file_path` em `.forge` também sai com rc 0 (sem efeito real, o Write não grava em pasta). O `mv` e o `ln` já são recusados pela regra geral "o hook não modela o caminho". Bloqueante A1.
- **Hard link: coberto no shell, não no inode.** Criar o elo pelo terminal já recusa (`ln`, `cp -l`, `cp --link`, `cp -al`: rc 2, regra geral). Mas um elo que já exista (criado pelo interpretador, livre pela ADR 0009 seção 6, ou antes da trava) é escrito sem recusa: `echo x >> elo.jsonl` e o Write em `elo.jsonl` saem com rc 0, porque o hook confere o caminho resolvido e não `st_nlink`/`st_ino`. O gatilho depende de criar o elo pelo interpretador, que a ADR deixa livre: recomendado A2.

## Achados
- A1 (bloqueante) hooks/conformidade.py:4529 · Diretório acima não é trava (A2 da segurança do #1159): `cp -r falso/run .forge/`, `cp -r falso/.forge .` e `rsync -a falso/ .forge/` trocam o registro com rc 0 (S1 a S3). Trave o alvo ancestral de `.forge/run/autoria.jsonl` (e de `forge/run/`), com teste e mutante.
- A2 (recomendado) hooks/conformidade.py:4530 · Hard link já existente para o registro escapa: `echo x >> elo.jsonl` e Write em `elo.jsonl` (mesmo inode) saem rc 0. Conferir `st_ino`/`st_dev` do destino existente contra o do registro fecharia o caso; criar o elo pelo shell já é recusado.

## Sondas
- S1 · `cp -r falso/run .forge/` (PeloTerminalNoForge, `.forge/run/autoria.jsonl` existente) · espera: rc 2, R-REVIEW M9.2 · obtido: rc 0, sem recusa
- S2 · `rsync -a falso/ .forge/` (mesma montagem) · espera: rc 2, R-REVIEW M9.2 · obtido: rc 0, sem recusa
- S3 · `cp -r falso/.forge .` (mesma montagem) · espera: rc 2, R-REVIEW M9.2 · obtido: rc 0, sem recusa

## Parecer
Reprovado. A trava faz o que promete no caminho do arquivo (Write, Edit, `>>`, `tee -a`, `cp` para `run/`, `sed -i`, `truncate`, `dd of=`, `rm`, recuos `..`, `cd`) e no recuo do diretório comum; o código é curto, legível, fica depois da política como o comentário diz, e os 6 mutantes morrem. Falta o diretório acima, que o A2 da segurança do #1159 e as etapas E1.25/E1.26 pedem: hooks/conformidade.py:4529 · copiar `run/` ou `.forge/` inteiros para o ancestral troca o registro sem recusa · conferir se `.forge/run/autoria.jsonl` (ou `forge/run/autoria.jsonl`) fica sob o alvo e o alvo é diretório que existe ou recebe pasta (`cp -r`, `rsync`), com caso no teste e mutante declarado · bloqueia. O hard link (A2) não bloqueia: criar o elo pelo shell já é recusado, e pelo interpretador é livre pela ADR 0009 seção 6.
