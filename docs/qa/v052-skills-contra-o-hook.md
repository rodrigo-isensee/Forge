---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-skills-contra-o-hook
commit: 17ccd46ea99828727e85a476feaaefba523aa5db
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 4
data: 2027-01-02
---
# QA: v052, PR 2094 (rodada 2, E900.1784)

Aprovado. O bloqueante da rodada 1 está resolvido. Ficam quatro pontos recomendados, nenhum com ordem errada no texto de hoje. Revalidado só o delta be7b7cc1b4f71fa414f62b00e981e2ac21fc83f6..17ccd46ea99828727e85a476feaaefba523aa5db (o teste e o fragmento de changelog).

Afrouxamento real: não. Contra a base, o PR só acrescenta dois arquivos (o teste e o fragmento de changelog); nenhum teste, regra, invariante ou configuração existente muda. No delta, o leitor ficou mais estrito: lista mais caminhos, exige piso por pasta e deixa de conferir a ordem cujo sujeito não é papel.

- ci: 17ccd46ea99828727e85a476feaaefba523aa5db verde

## Achados
- A1 (recomendado) tests/test_skills_contra_o_hook.py:33 · sem crases, `.gitignore`, `Makefile`, `x.txt` ou caminho sem extensão não saem em lista nenhuma, e a docstring promete listar com ou sem crases. Nunca contam como conferidos. Ampliar o padrão ou escrever o limite
- A2 (recomendado) tests/test_skills_contra_o_hook.py:108 · há piso para agents/ e skills/, não para stacks/: sem a pasta stacks/ o teste segue verde. Hoje não há ordem conferida lá, então o piso teria de contar arquivos lidos
- A3 (recomendado) tests/test_skills_contra_o_hook.py:83 · a mensagem manda citar o outro papel antes do verbo; em agents/, isso deixa a ordem como não conferida (dono mais citado são dois), em vez de conferida contra o citado. A mensagem deveria dizer isso
- A4 (recomendado) tests/test_skills_contra_o_hook.py:35 · com outra palavra entre o sujeito e o verbo ("o dev pode gravar", "quem desenvolve grava"), a ordem segue atribuída ao papel citado antes. Limite escrito na docstring; sem caso no texto de hoje

## Achados da rodada 1, um a um
| Rodada 1 | Situação | Prova |
|---|---|---|
| A1, bloqueante: caminho não reconhecido sumia sem `não conferido` | resolvido | `.gitignore` de skills/qa-testing/SKILL.md:43 agora é listado; `.gitignore`, `Makefile`, `LICENSE`, `x.toml`, chaves e espaço entre crases são listados; o teste novo cai no leitor de be7b7cc1. O resto sem crases é o A1 desta rodada |
| A2, recomendado: papel atribuído errado | parcial, basta para este item | "o dev grava" sai como não conferido; o limite restante está na docstring (A4). A ordem da volta permitia escrever o limite |
| A3, recomendado: piso só do total | parcial | sem skills/ ou sem agents/ o teste cai; sem stacks/ segue verde (A2) |

Por que o A1 desta rodada não bloqueia: o caso real da rodada 1 e as entradas da sonda S12 saem listados. Na varredura, no texto de hoje, dos nomes com ponto ou barra, não achei ordem de gravação a um papel que fique fora das duas listas; há um nome de arquivo em árvore de pasta (`<recurso>.routes.ts`, em stacks/node-react/skills/node-backend/SKILL.md:20), que descreve o arquivo e não manda gravar.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| O que não dá para ler sai como não conferido | `test_caminho_que_o_padrao_nao_reconhece_sai_como_nao_conferido`, sondas S1 e S2 | caminho não reconhecido | passou (A1 recomendado) |
| Sujeito que não é papel não é conferido | `test_o_que_nao_e_ordem_clara_sai_como_nao_conferido`, sonda S3 | permissão | passou no caso colado ao verbo (A4) |
| Piso por pasta | sondas S4 a S6 | vazio | passou em agents/ e skills/ (A2) |
| Lista só na falha | sondas S7 e S8 | n/a | passou |
| Mensagem diz o que fazer | `test_skill_que_manda_gravar_onde_o_papel_nao_pode_reprova`, sonda S9 | n/a | passou (A3) |
| Saída sem controle de terminal | `test_link_nao_e_lido_e_a_lista_sai_sem_controle_de_terminal`, sonda S8 | caractere de controle | passou |
| Link não é seguido | mesmo teste | link para arquivo | passou para arquivo; pasta ligada não sondada |

## Sondas
- S1 · nomes entre crases fora do padrão, no lugar do alvo · espera: não conferido · obtido: listados
- S2 · "grava em .gitignore", sem crases · espera: não conferido · obtido: não sai em lista nenhuma (A1)
- S3 · "o dev pode gravar", depois de "o `tech-lead` confere" · espera: não conferido · obtido: conferido como tech-lead (A4)
- S4 · pasta skills/ apagada · espera: falha · obtido: falha no piso de skills/
- S5 · pasta agents/ apagada · espera: falha · obtido: falha no piso de agents/
- S6 · pasta stacks/ apagada · espera: falha · obtido: passa (A2)
- S7 · teste do repositório verde · espera: só a contagem · obtido: nenhuma linha de não conferido
- S8 · ordem proibida e ESC e bidi numa skill · espera: falha com a lista, sem controle cru · obtido: falha com 148 linhas, sem ESC nem bidi
- S9 · "o tech-lead grava em `docs/reviews/x.md`" em agents/qa-engineer.md · espera: conferido como tech-lead · obtido: não conferido (A3)

## Cenários e resultado real
- Teste do item no head (`python3 -B -m unittest tests.test_skills_contra_o_hook -v`, Python 3.14.4): 6 testes, OK; 16 ordens conferidas, 147 não conferidas.
- Merge simulado com a develop em c5ed6a38467ef296cdba5437039659c6db1e80c9 (árvore 2bf696486bd59fc45270de9a027c29ed8ee6aa0d): 6 testes, OK, mesmas contagens.
- Testes novos contra o leitor de be7b7cc1 (cópia descartável): 6 testes, 13 falhas e 2 erros; caem os de caminho não reconhecido, de sujeito que não é papel e da mensagem.
- Sem suíte e sem mutação locais (o brief proíbe). O delta não toca código de controle; não há mutantes a declarar.
- CI no head: `gh pr checks 2094` sem check vermelho; `bateria (espera parecer)` pendente, os de push na develop e a cobertura em `skipping`.
- Não sondado: pasta ligada por link dentro de skills/ ou agents/. A sonda com links não foi executada, por recusa de um hook da sessão.
- Achados recorrentes: sem linha nova.

### Vermelho antes do verde
A entrega é só o teste, sem código de produção a reverter: contra a base os testes passam e o comando sai 1. A prova de que o teste fica vermelho é a das sondas e a da rodada contra o leitor anterior.

`forge-testes --vermelho f55cc27c22776c2b9ffaca273d1cb906e4e97810 --modulos test_skills_contra_o_hook` (rc=1):

```
vermelho: base=f55cc27c2277 head=17ccd46ea998 módulos=test_skills_contra_o_hook (restrito por --modulos)
revertidos à base: changelog.d/v052-skills-contra-o-hook.md
mantidos no HEAD: tests/test_skills_contra_o_hook.py
contagem: não prova (passa na base)=6
nenhum teste prova a mudança.
```

## Rodada 1 (E900.1768, head be7b7cc1b4f71fa414f62b00e981e2ac21fc83f6): reprovado
Registro anterior, mantido. Escopo completo; bugs médios 1, baixos 2; 2027-01-01; CI do head verde.

Reprovado por um requisito da entrega (A1): o que o teste não consegue ler tem de sair listado como não conferido, e havia caminho que não saía em lista nenhuma. O restante do pedido passou. Afrouxamento real: não.

### Achados da rodada 1
- A1 (bloqueante) tests/test_skills_contra_o_hook.py:21 · caminho que o padrão não reconhece some sem `não conferido`, contra o requisito e o texto do próprio teste: `.gitignore` em skills/qa-testing/SKILL.md:43 não é listado. Corrigir: listar como não conferido todo trecho com cara de arquivo não reconhecido
- A2 (recomendado) tests/test_skills_contra_o_hook.py:42 · em skill, o último agente citado antes do verbo não é o sujeito: "O `tech-lead` confere e o dev grava em `docs/reviews/x.md`" sai como ordem do tech-lead e passa. Sem caso no texto de hoje
- A3 (recomendado) tests/test_skills_contra_o_hook.py:83 · o piso de 10 é do total (hoje 16: 15 de agentes, 1 de skill, 0 de pacote de stack): sem a pasta skills/ ou sem stacks/ o teste do repositório segue verde. Piso por origem resolve

### Sondas da rodada 1
- S1 · ordem proibida em skill do repositório · espera: reprova com arquivo, papel e caminho · obtido: rc=1, skills/qa-testing/SKILL.md, qa-engineer, docs/reviews/<pedido>.md
- S2 · ordem proibida em agente · espera: reprova · obtido: rc=1, agents/devops-engineer.md, devops-engineer
- S3 · ordem proibida em agente e em skill de pacote de stack · espera: reprovam · obtido: rc=1 nos dois, com arquivo, papel e caminho
- S4 · ordem permitida em skill e em skill de pacote · espera: passa · obtido: rc=0, conferidas de 16 para 18
- S5 · ordem sem papel em skill · espera: não conferida · obtido: rc=0, listada como não conferido
- S6 · cópia da configuração do hook: docs/qa/ só do tech-lead · espera: o teste muda · obtido: rc=1, recusa das ordens do qa-engineer
- S7 · cópia da configuração: docs/reviews/ aceita qa, com a ordem proibida · espera: a ordem deixa de ser recusada · obtido: 0 recusas; o caso sintético cai (0 != 2)
- S8 · configuração ilegível · espera: reprova · obtido: rc=1, política inválida
- S9 · lista de ordens conferidas vazia · espera: falha · obtido: 1 falha no teste do repositório
- S10 · pasta skills/ apagada · espera: falha · obtido: rc=0, 15 conferidas (A3)
- S11 · pasta stacks/ apagada · espera: falha · obtido: rc=0, 16 conferidas (A3)
- S12 · "grava em" seguido de `Makefile`, `x.toml` ou caminho com chaves ou espaço · espera: não conferido · obtido: não sai em lista nenhuma (A1)

### Critério → teste → resultado da rodada 1
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Ordem proibida em skill, agente e pacote reprova com papel e caminho | S1 a S3 | permissão | passou |
| Ordem permitida passa | S4 | permissão | passou |
| O que não dá para ler sai como não conferido | S5, S12 | caminho não reconhecido | falhou (A1) |
| A regra vem do hook, sem cópia no teste | S6 a S8 | configuração inválida | passou |
| Lista de conferidas vazia derruba o teste | S9 a S11 | vazio | passou no vazio total; parcial em A3 |

Das frases de gravação nas skills, na rodada 1 só 1 era conferida; as demais saíam como não conferidas.
