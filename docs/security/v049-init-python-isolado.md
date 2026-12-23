---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-init-python-isolado
commit: 09a604c8df1b0e8585b9a2b99ae3306bc888f9e2
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-23
---
# Review de segurança: v049 (PR 1681, `forge-init` com o interpretador isolado)

- ci: 09a604c8df1b0e8585b9a2b99ae3306bc888f9e2 verde

Etapa E1.3471. Lido: `bdc2e194..09a604c8`, em `bin/forge-init`, nos testes, na spec de mutação e no fragmento.

**Afrouxamento real: não.** As 7 linhas mudadas só ganham `-I`, que restringe o que o interpretador carrega. Nenhuma checagem, recusa ou teste saiu.

## Gatilhos
Gatilhos: nenhum da lista; classe C por `bin/forge-init`, em `SENSIVEIS` de `tests/catraca.py`.

## Achados

## Sondas

## Ataques do brief
**Ameaça:** quem escreve no repositório que a pessoa vai adotar planta um módulo com nome da biblioteca padrão e ganha execução com a conta dela quando o `forge-init` roda ali.

Sondas locais, em projeto temporário e com HOME próprio, na base e no head. Cada vetor rodou em quatro cenários: projeto novo, `settings.json` existente, `--sem-versionar` e `--forcar`.

| Vetor | Base | Head |
|---|---|---|
| Sem armadilha (controle) | sai 0 | sai 0 |
| Módulo na pasta corrente (`json`, `re`, `copy`, `pathlib` e outros) | executado, sai 1 | não executado, sai 0 |
| `PYTHONPATH` para a pasta plantada, com `sitecustomize` | executado, sai 1 | não executado, sai 0 |
| `PYTHONPATH=:` (elemento vazio, vale a pasta corrente) | executado, sai 1 | não executado, sai 0 |
| Pacote do usuário no HOME (`usercustomize` e `.pth`) | executado, sai 0 | não executado, sai 0 |
| `PYTHONUSERBASE` para a pasta plantada | executado, sai 0 | não executado, sai 0 |
| `PYTHONHOME` para pasta vazia | sai 2, não acha o interpretador | ignorado, sai 0 |
| `PYTHONSTARTUP` | não executado | não executado |

- O `PYTHONSTARTUP` só vale em sessão interativa: a base já era imune, e a linha não prova ganho.
- Nos dois vetores do pacote do usuário a base executava o código e terminava com sucesso, sem sinal para a pessoa.
- As 9 chamadas têm `-I` (linhas 36, 69, 76, 94, 143, 212, 228, 250 e 272). Um `python3` espião no início do PATH, em três execuções, só recebeu chamadas com `-I`.

## Outros programas chamados pelo `forge-init`
**Nenhum importa da pasta corrente.** Os externos são o git e os utilitários do sistema (`find`, `sort`, `sed`, `head`, `grep`, `tr`, `paste`, `basename`, `dirname`, `mkdir`, `chmod`): nesta máquina, todos binários, nenhum script. O `bwrap` só é procurado, não executado.

- Iscas executáveis com os nomes `git`, `sed`, `grep` e `python3` na raiz do projeto: nenhuma executada.
- `.git/config` do projeto com `core.fsmonitor`, `core.pager`, `core.sshCommand` e um alias `rev-parse` apontando para uma isca, mais um hook `post-index-change`: nada executado. Controle: um `git status` no mesmo projeto disparou a isca.

## Limites
- Sobra o que é da máquina, não do repositório: PATH com a pasta corrente, `BASH_ENV` e o `sitecustomize` do sistema. Quem controla isso já executa código na conta da pessoa.
- Os links simbólicos do destino são outro corte e não foram avaliados aqui.
- O alcance do teste estrutural está no A1 do review do `tech-lead`; não o repito. Hoje nenhuma chamada usa as formas que escapam dele.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usados: leitura do diff, sondas em shell e o CI do head, com a suíte e a mutação da spec verdes. Nenhuma varredura de dependências: o diff não traz nenhuma.
