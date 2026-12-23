---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-git-lido-sem-programa-da-copia
commit: 0200078bc868b7e1f9d37019f620f154bab58d2b
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 1
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-23
---
# QA: `git_lido` sem programa da config da cópia (PR 1689, E1.3540)

**Reprovado**, por um bloqueante. As iscas do PR executam na base e não no head, os mutantes declarados morrem e a leitura real do `origin` https segue igual. Mas a config da cópia ainda executa programa no `ls-remote` e no `fetch`, que é o que o item promete fechar. O review e a segurança acharam o mesmo vetor neste head; eu o reproduzi em repositórios e HOME temporários. O furo já existia na base.

**Há afrouxamento real: não.** Nenhuma guarda anterior saiu, nenhum teste perdeu asserção e `tests/config.json` não mudou. O teste da camada `ext::` segue com o caso original e ganhou um segundo caminho.

- ci: 0200078bc868b7e1f9d37019f620f154bab58d2b verde

Lido em `gh pr checks 1689` e nos check-runs do sha: concluídos com sucesso ou pulados; `bateria` e `catraca` esperam parecer e rótulo. Não rodei a suíte inteira.

## Achados
- A1 (bloqueante) bin/forge_pareceres.py:382 · `alias.remote-<nome>=!prog` da cópia, com `remote.origin.vcs=<nome>` ou URL `<nome>::x`, executa no `ls-remote` e no `fetch` para `file` e `ssh` (e na `lista_fechada`), e para `none` fora da rede. Reproduzido na base e no head; sem isca nem mutante no PR
- A2 (recomendado) bin/forge_pareceres.py:25 · `core.askPass=` vazio também desliga o `SSH_ASKPASS` do ambiente do usuário: a credencial que a base lia (rc 0) sai 128 no head, sem aviso no changelog

## Critério → teste → resultado
Não há especificação com `CA-n`: as obrigações vêm do brief e do corpo do PR.

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Iscas do PR executam na base e não no head | classe `GitLidoSemProgramaDaCopia` (17 testes) e `--vermelho` | programa apontado pela config da cópia | passou |
| Nenhum programa da config da cópia na rede | sondas próprias de apelido | nome de transporte liberado | **falhou** (A1) |
| `origin` https real segue lido; `forge-check pr` igual | base e head na mesma cópia | leitura legítima | passou |
| `origin` nu, worktree de repositório nu, subpasta e submódulo seguem lidos | sondas próprias | `safe.bareRepository=explicit` | passou |
| Credencial do usuário segue respondendo | testes do PR; sonda de `SSH_ASKPASS` | ajudante global; pergunta por programa do ambiente | parcial (A2) |
| Um mutante por guarda mudada morre | spec do pedido no CI | cada opção e variável nova | passou (14 de 14) |

## Vermelho antes do verde
`bin/forge-testes --vermelho 1976c763dbc9ee43b576876c1aa67b26d39461fc --modulos test_forge_pareceres`, saída 0:

```
vermelho: base=1976c763dbc9 head=0200078bc868 módulos=test_forge_pareceres (restrito por --modulos)
revertidos à base: bin/forge_pareceres.py, changelog.d/v049-git-lido-sem-programa-da-copia.md
mantidos no HEAD: tests/mutantes/v049-git-lido-sem-programa-da-copia.json, tests/test_forge_pareceres.py
```

Na classe `GitLidoSemProgramaDaCopia`, 15 testes saem `H=ok · B=falha · prova (asserção)`: `ask_pass`, `clone_parcial_no_fetch`, `clone_parcial_no_tem_commit`, `comando_dos_refs_alternativos`, `credential_helper`, `credential_helper_por_url`, `fora_da_rede_nenhum_protocolo`, `git_proxy`, `manutencao_automatica`, `repositorio_nu_versionado_em_subpasta`, `sem_pergunta_no_terminal`, `ssh_command`, `submodulo`, `uploadpack` e `uploadpack_por_include`. Os 2 casos legítimos (`origin_em_arquivo_e_worktree_seguem` e `origin_https_segue`) passam na base, como esperado. Nenhum teste cai no head.

## Mutação
Log do job `mutação (specs do diff)` do run 51425863303 (`base=698e92a8abb33cac3d5fbea2ba5c47507a043fd8`, `rev=8936e1a9c40b`), spec `tests/mutantes/v049-git-lido-sem-programa-da-copia.json`: os 14 mutantes saem `morreu`, nenhum sobrevivente e nenhum sem veredito.

| Guarda (`bin/forge_pareceres.py`) | Mutantes | Resultado |
|---|---|---|
| linha 32 e 33: `--upload-pack` no `ls-remote` e no `fetch`, sem submódulo, sem manutenção | 4 | morreram |
| linha 25 a 27: `ssh`, `askPass`, refs alternativos, repositório nu | 4 | morreram |
| linha 363: `credential.helper` vazio | 1 | morreu |
| linha 382: protocolos (`git`, `https`, fora da rede) | 3 | morreram |
| linha 383: busca preguiçosa e pergunta no terminal | 2 | morreram |

`bin/forge-mutante --cobertura --base 1976c763dbc9ee43b576876c1aa67b26d39461fc` saiu 0 (a condição da linha 382 coberta). A spec cobre as guardas escritas; não cobre a que falta (A1).

## Cenários e resultado real

### A1
Passos, em cópia temporária clonada de um remoto `file://`: `git config alias.remote-file '!<isca>'` e `git config remote.origin.vcs file`; depois `git_lido` com `ls-remote origin refs/heads/develop`. Esperado: a isca não roda. Obtido no head: rc 128 e a isca rodou.

| Forma | Base | Head |
|---|---|---|
| `vcs=file` e `vcs=ssh`, em `ls-remote` e `fetch` | executa | executa |
| URL `file::x` e `ssh::x`, em `ls-remote` | executa | executa |
| `vcs=none`, em `remote show` | executa | executa |
| `lista_fechada` com `vcs=file` | executa | executa (devolve None) |
| `vcs=https` e `https::x` | não executa | não executa |

- Severidade alta: falha de segurança no próprio requisito do item; pede quem já escreva na cópia. Responsável: `tech-lead` (autor). O conserto e a ressalva sobre o `!` estão nos pareceres de review e de segurança; não o testei.
- Pede uma isca por nome liberado e o mutante correspondente.

### A2
`SSH_ASKPASS` no ambiente, apontando para um programa do próprio usuário, e `credential fill` pelo `git_lido`: base rc 0 com a resposta dele; head rc 128. O `GIT_ASKPASS` já era retirado antes. Responsável: `tech-lead`; preservar o do ambiente ou declarar no changelog.

### Outras iscas próprias (além das do PR)
| Isca | Base | Head |
|---|---|---|
| `uploadpack` em `config.worktree`; grupo `remotes.origin` com `uploadpack` | executa | não executa |
| `core.sshCommand` por `includeIf` | executa | não executa |
| `vcs` ou URL com ajudante de nome próprio e `protocol.allow=always`, sem apelido | não executa | não executa |
| `origin` apontado para repositório nu com config hostil; `fetch.bundleURI`, hooks e fsmonitor | não executa | não executa |

### Leitura real e `forge-check pr`
- Na mesma cópia, base e head: `remote get-url` rc 0, `ls-remote origin refs/heads/develop` rc 0 com o mesmo sha, `fetch` rc 0, `repositorio_do_remoto` igual e `lista_fechada` None.
- `forge-check pr v049 --previo --base develop`, rodado antes dos pareceres na cópia: rc 1 nos dois, com saída idêntica.
- Ambiente: o proxy desta sessão pede `http.proxyAuthMethod`, que vem por variável `GIT_*`, retirada pelo `git_lido` na base e no head; sem ela, o `ls-remote` sai 128 nos dois. Para medir, repus só essa chave por um `git` no PATH, igual para os dois.

## O que não verifiquei
- Só o git 2.53.0. A guarda da busca preguiçosa depende de o git conhecer `GIT_NO_LAZY_FETCH`, limite que o PR declara.
- `origin` https privado com senha real e clone parcial de um repositório grande.
- Acessibilidade e E2E de tela: não se aplicam.
- Sem arquivo em `docs/qa/bugs/`: o brief limita o envio a este parecer; os passos estão acima.
