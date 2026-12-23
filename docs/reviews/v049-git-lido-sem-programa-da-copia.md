---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-git-lido-sem-programa-da-copia
commit: 0200078bc868b7e1f9d37019f620f154bab58d2b
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-23
---
# Review: `git_lido` sem programa da config da cópia (PR 1689, E1.3528)

## Achados
- A1 (bloqueante) bin/forge_pareceres.py:382 · `remote.origin.vcs=file` (ou `ssh`, ou URL `file::x`) com `alias.remote-file=!programa` na config da cópia executa o programa no `ls-remote` e no `fetch`, também pela `lista_fechada`: o nome liberado em `GIT_ALLOW_PROTOCOL` libera o ajudante de mesmo nome (S1 a S4)
- A2 (recomendado) bin/forge_pareceres.py:382 · fora da rede, `none` não é lista vazia: libera o transporte `none`, e `alias.remote-none` executa (S5); no git sem `GIT_NO_LAZY_FETCH`, também no `cat-file` do `tem_commit` em clone parcial (S6). Feche junto com o A1
- A3 (recomendado) changelog.d/v049-git-lido-sem-programa-da-copia.md:2 · faltam os avisos a quem usa: `origin` http:// ou git://, `core.sshCommand` e `credential.helper` só da cópia deixam de valer; a `lista_fechada` cai no ref local sem avisar, e ele pode estar velho
- A4 (recomendado) bin/forge_pareceres.py:25 · `core.askPass=` vazio também desliga o `SSH_ASKPASS` do ambiente do usuário na credencial https: na base ele responde, no head sai 128. Ponha no changelog ou preserve o do ambiente
- A5 (recomendado) bin/forge_pareceres.py:411 · o motivo do `fetch` se perde: num git que não conhece `--no-auto-maintenance` (simulado), a Recusa diz só que o commit falta depois do fetch. Leve a 1.ª linha do stderr à Recusa ou declare a versão mínima do git

## Sondas
- S1 · `git_lido(c, "ls-remote", "origin", "refs/heads/develop")` com `remote.origin.vcs=file` e `alias.remote-file=!isca` · espera: a isca não roda · obtido: (128, "") e a isca rodou; o mesmo com `ssh`
- S2 · `git_lido(c, "fetch", "-q", "origin", "develop")` com `remote.origin.vcs=file` e `alias.remote-file=!isca` · espera: a isca não roda · obtido: (128, "") e a isca rodou; o mesmo com `ssh`
- S3 · `git_lido(c, "ls-remote", ...)` com `remote.origin.url=file::x` e `alias.remote-file=!isca` · espera: a isca não roda · obtido: (128, "") e a isca rodou; o mesmo com `ssh::x`
- S4 · `lista_fechada(c)` com `remote.origin.vcs=file` e `alias.remote-file=!isca` · espera: a isca não roda · obtido: None e a isca rodou
- S5 · `git_lido(c, "remote", "show", "origin")` com `remote.origin.vcs=none` e `alias.remote-none=!isca` · espera: a isca não roda · obtido: (128, "") e a isca rodou
- S6 · `git_lido(c, "cat-file", "-e", <sha ausente>)` em clone parcial, `vcs=none` e `alias.remote-none=!isca`, sem a `GIT_NO_LAZY_FETCH` (git antigo simulado) · espera: a isca não roda · obtido: (128, "") e a isca rodou; com a variável, não rodou

## Parecer
**Reprovado**, por um bloqueante. O item promete que o `git_lido` não executa programa apontado pela config da cópia nos comandos de rede, e o A1 mostra que ainda executa. O furo já existia na base; bloqueia porque é o próprio requisito do item, não por regressão. O mesmo vetor já está descrito em `hooks/conformidade.py:337-342`.

Conserto sondado para A1 e A2: em `SEM_CONFIG_DA_COPIA`, `-c alias.remote-<nome>=false` para `file`, `ssh` e `none`. Com ele, a isca não rodou em `vcs=file`, `vcs=ssh`, `file::x`, `ssh::x` e `remote show` com `none`, e o `ls-remote` legítimo respondeu. O `https` não rodou a isca nem sem o conserto, porque o git acha antes o ajudante dele. Pede teste e mutante por nome.

**Afrouxamento real: não.** Nenhuma guarda anterior saiu e nenhum teste perdeu asserção.

### O que passa a falhar para o usuário legítimo
| Caso | Resultado medido | Claro? |
|---|---|---|
| Clone parcial sem o arquivo da lista (`--no-checkout`) | Recusa que nomeia o arquivo e o comando que falhou | Sim, mas não cita o clone parcial |
| Clone parcial com checkout e clone raso | Leem a lista | Não falha |
| `origin` http:// ou git:// | `ls-remote` sai 128; a `lista_fechada` usa o ref local | Não: sem aviso (A3). O `publicar` já recusava http:// com motivo |
| `core.sshCommand` só da cópia | O `ssh` do PATH roda; se não autentica, usa o ref local | Não: sem aviso (A3) |
| `credential.helper` só da cópia | Zerado; o da config global responde. Sem outro, a rede falha, sem pergunta no terminal | Não: sem aviso (A3) |
| `SSH_ASKPASS` do ambiente | Deixa de responder | Não (A4) |
| Submódulo | O `fetch` não entra nele; o commit da `develop` chega | Não falha |
| Git sem `--no-auto-maintenance` | Se a `develop` avançou, Recusa por commit ausente | Em parte (A5) |
| Worktree de repositório nu | Lê a lista | Não falha |

### Os três caminhos além do brief
Submódulo, refs alternativos e manutenção automática cabem no item: são programas da config da cópia alcançados pelo mesmo `fetch`, cada um com teste e mutante.

### O teste da camada `ext::`
A ampliação de `test_protocolo_ext_da_copia_nao_roda` é correta e necessária. Sondado direto no git: `protocol.ext.allow=never` sozinho segura, `GIT_ALLOW_PROTOCOL` sozinha também, e sem as duas o comando executa. Sem o `git` que tira a variável, o mutante antigo dessa guarda (`tests/mutantes/v0481-f1p2-c2b-4.json`) sobreviveria. O caso original segue no teste.

### O que foi conferido
- As classes `GitLidoSemProgramaDaCopia` e `ListaFechada`: 36 testes verdes.
- O trecho `de` dos 154 mutantes declarados sobre `bin/forge_pareceres.py` aparece uma vez só no head.
- CI do head: suíte (10 partes) e mutação da spec nova verdes; pendentes só `bateria` e `catraca`, à espera do parecer e do rótulo. A mutação do CI cobriu só a spec nova, não a antiga da camada `ext::`.
- Só o git 2.53.0 foi exercitado; as versões antigas foram simuladas.

- ci: 0200078bc868b7e1f9d37019f620f154bab58d2b verde
