---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-origin-com-e-sem-git
commit: 2f43dd3541375ac40edb99efd83e58a5c0f7eee7
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-30
---
# QA: v052, endereço do repositório com e sem .git (PR 2009, E900.1125)

- ci: 2f43dd3541375ac40edb99efd83e58a5c0f7eee7 verde

afrouxamento real: sim. O registro de autoria, e com ele a publicação do parecer, passa a aceitar o clone cujo `origin` difere do da sessão só pelo `.git` do fim, caso que a develop recusa. Vale para qualquer forma de endereço, inclusive caminho local, em que as duas grafias podem nomear pastas diferentes. Está dentro da decisão do dono de 30/12 (pode tratar com e sem `.git` como o mesmo). Nas demais diferenças da tabela abaixo, a recusa é a mesma da develop. O rótulo de afrouxamento se aplica.

## Plano
Escopo: a comparação de `origin` em `clone_liberado` (`hooks/conformidade.py`). Sem especificação de UX; os critérios são os itens do brief. Acessibilidade e E2E de tela: n/a. Permissão: o limite é o clone de outro repositório.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 com e sem `.git` contam como o mesmo | CT-01, CT-02 | as duas ordens; https e ssh | passou |
| CA-2 barra, maiúsculas, protocolo e nome parecido seguem recusados | CT-01, CT-02 | um só `.git`, ao pé da letra | passou |
| CA-3 a trava recusa cópia de outro repositório | CT-02, CT-03 | outro dono, outro nome, nome parecido | passou |
| CA-4 sem `origin` recusa | CT-01, CT-02, CT-03 | ausente e vazio | passou |

## Cenários e resultado real

### CT-01: módulo novo no head e vermelho na base
`python3 -m unittest -v tests.test_origin_com_e_sem_git`: `Ran 4 tests`, `OK`.

`bin/forge-testes --vermelho bb8a7215926e2070d6f4b3370e4ad6e80c72cf51 --modulos test_origin_com_e_sem_git` (rodado como root, aviso da ferramenta):

```
vermelho: base=bb8a7215926e head=2f43dd354137 módulos=test_origin_com_e_sem_git (restrito por --modulos)
revertidos à base: changelog.d/v052-origin-com-e-sem-git.md, hooks/conformidade.py
...test_com_e_sem_git_registram_nas_duas_ordens · H=ok · B=falha · prova (asserção)
...test_endereco_vazio_dos_dois_lados_nao_grava · H=ok · B=falha · prova (asserção)
...test_qualquer_outra_diferenca_segue_recusada · H=ok · B=falha · prova (asserção)
...test_sem_origin_recusa_sem_erro_interno · H=ok · B=ok · não prova (passa na base)
contagem: não prova (passa na base)=1; prova (asserção)=3
```

O quarto passa na base porque a recusa sem `origin` não muda; a guarda que ele protege é nova no diff.

### CT-02: develop e head lado a lado, pelo hook
Mesma sonda contra a árvore da base e a do head, em repositórios temporários, sem servidor.

| Endereço do clone contra o da sessão | develop | head |
|---|---|---|
| iguais, com ou sem `.git` | registra | registra |
| só o `.git` do fim difere: https e forma curta de ssh nas duas ordens, `ssh://` numa | recusa | registra |
| barra no fim (`repo/` ou `repo.git/` contra `repo` ou `repo.git`) | recusa | recusa |
| `repo/.git` contra `repo/` | recusa | registra |
| `repo/.git` contra `repo` | recusa | recusa |
| maiúsculas no nome, no dono, na máquina; `.GIT` | recusa | recusa |
| ssh contra https; `ssh://` contra a forma curta | recusa | recusa |
| nome parecido (sufixo, hífen, letra a menos, `.github`, `git` sem ponto) e outro dono | recusa | recusa |
| caminho local que só difere pelo `.git` | recusa | registra |
| sem `origin` no clone, na sessão ou nos dois | recusa | recusa |

As linhas que mudam são só as que diferem por um `.git` no fim.

### CT-03: develop e head lado a lado, até a publicação
Hook seguido do `parecer publicar`, com `gh` falso.

| Cópia | develop | head |
|---|---|---|
| `origin` igual ao da sessão (controle) | rc=0, publica | rc=0, publica |
| clone sem `.git`, sessão com | rc=1, sem envio | rc=0, publica |
| clone com `.git`, sessão sem | rc=1, sem envio | rc=0, publica |
| outro repositório | rc=1, sem envio | rc=1, sem envio |
| nome parecido | rc=1, sem envio | rc=1, sem envio |
| sem `origin` | rc=1, sem envio | rc=1, sem envio |

Saída das recusas no head: `parecer publicar: recusado; nada gravado` e `autoria: sem registro de que o papel ... gravou este texto (M9.1)`.

### CT-04: mutantes
`bin/forge-mutante --cobertura --base bb8a7215926e2070d6f4b3370e4ad6e80c72cf51`: as duas linhas mudadas do hook saem `coberta` (`declarado, não provado`), sem linha descoberta. A rodada local de mutação não foi feita (máquina carregada, por instrução); a prova é a do CI no mesmo sha: `mutação (specs do diff)` verde para `tests/mutantes/v052-origin-com-e-sem-git.json` e `tests/mutantes/v049-e1819-3b.json`.

### CI
`gh pr checks 2009` no head testado: suíte (10 partes), instalação, verificações longas, mutação e conferência da catraca verdes; pendentes só os que esperam o parecer e o rótulo. A branch andou depois só com os pareceres de review e de segurança.

## Não verificado
Suíte inteira e mutação não rodaram nesta máquina; log dos jobs do CI não foi lido.
