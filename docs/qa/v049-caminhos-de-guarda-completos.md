---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-caminhos-de-guarda-completos
commit: 33f23a1142afbd3fe9a779eadecd769f90873636
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-23
---
# QA: v049 (E1.3572), caminhos de guarda completos da marca sem guarda (PR 1694)

Escopo testado: diff de 0e4dbca8 a 33f23a11 (`bin/forge-changelog`, ADR 0021 item 3, `tests/test_changelog_guarda.py`, duas specs de mutante e o fragmento). Acima do head revisado há só os pareceres de review e de segurança.

**Afrouxamento real: não.** A lista só cresce: seis entradas novas, nenhuma retirada, e a marca fica mais difícil de obter. A mudança na spec antiga só acompanha a linha alterada.

- ci: 33f23a1142afbd3fe9a779eadecd769f90873636 verde

## Critério → teste → resultado
| Critério (E1.3535) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A release que toca só um dos seis é recusada por `--sem-guarda` | CT-01: `CaminhosCompletos.test_release_que_toca_so_um_deles_e_recusada` e sonda base x head | um caminho por release; nada gravado | passou |
| Idem por `sem-guarda-cabe` | CT-02: `SemGuardaCabe.test_rc_1_para_cada_caminho_de_guarda` e sonda base x head | rc 1 com o caminho listado | passou |
| Sair do caminho de guarda também conta | CT-03: `CaminhosCompletos.test_rename_para_fora_conta`; sonda de remoção | rename para fora e apagar | passou |
| `tests/catraca.py` casa só o arquivo | CT-04: `CaminhosCompletos.test_catraca_casa_so_o_arquivo` e sonda | nome vizinho (sufixo, pasta, outro pai) | passou |
| `--anexar` em entrada marcada refaz a conferência | CT-05: sonda base x head | caminho novo depois da release marcada | passou |
| Nenhum caminho antigo muda | CT-06: os 35 testes do módulo no head; sonda com `bin/` e `templates/projeto/.claude/` | prefixo, como antes | passou |
| ADR 0021 diz o mesmo que a constante | CT-07: leitura do item 3 contra a constante | `n/a` | passou |

Acessibilidade, E2E de tela e permissões de usuário: não se aplicam (mudança numa ferramenta de linha de comando).

## Cenários e resultado real

### Base x head (sonda própria, repositório descartável, um caminho por vez)
Ferramenta da base extraída de 0e4dbca8; a do head é a da cópia revisada.

| Só este arquivo mudou | Base: `sem-guarda-cabe` / `--sem-guarda` | Head: `sem-guarda-cabe` / `--sem-guarda` |
|---|---|---|
| `scripts/jarvis` | rc 0 / rc 0, gravou | rc 1 / rc 1, nada gravado |
| `.githooks/pre-push` | rc 0 / rc 0, gravou | rc 1 / rc 1, nada gravado |
| `migrations/0.5.0/migrar` | rc 0 / rc 0, gravou | rc 1 / rc 1, nada gravado |
| `stacks/python/pesados.json` | rc 0 / rc 0, gravou | rc 1 / rc 1, nada gravado |
| `templates/projeto/.githooks/pre-push` | rc 0 / rc 0, gravou | rc 1 / rc 1, nada gravado |
| `tests/catraca.py` | rc 0 / rc 0, gravou | rc 1 / rc 1, nada gravado |

- `release --anexar` numa versão já marcada, com um dos seis mudado depois: base rc 0 e grava; head rc 1 e não grava, nos seis.
- Apagar cada um dos seis: head rc 1, com o caminho listado.
- Iguais na base e no head (rc 0): `tests/catraca.pyi`, `tests/catraca.py.bak`, `docs/scripts/x`, `a/stacks/x`, `scripts_x/a`, `templates/projeto/.githooksx/a` e um arquivo solto chamado `scripts`, `stacks`, `migrations` ou `.githooks`.
- Iguais na base e no head (rc 1): `bin/ferramenta` e `templates/projeto/.claude/settings.json`.

### Vermelho antes do verde
`bin/forge-testes --vermelho 0e4dbca8f6aca0d32bc62d752d4567b9d335e97c --modulos test_changelog_guarda`

```
vermelho: base=0e4dbca8f6ac head=a57c0a3377a0 módulos=test_changelog_guarda (restrito por --modulos)
CaminhosCompletos.test_release_que_toca_so_um_deles_e_recusada · H=ok · B=falha · prova (asserção)
CaminhosCompletos.test_rename_para_fora_conta · H=ok · B=falha · prova (asserção)
SemGuardaCabe.test_rc_1_para_cada_caminho_de_guarda · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=32; prova (asserção)=3
```

`test_catraca_casa_so_o_arquivo` passa na base por construção (lá a catraca não está na lista); quem o prova é o mutante do arquivo exato, abaixo.

### Mutação (log do CI no head revisado)
Jobs `mutação (specs do diff)` do check-run do head, ambos concluídos com sucesso, sobre o merge 4d0acd6f (base 37ccf126).

`tests/mutantes/v049-caminhos-de-guarda-completos.json`: 7 de 7 mortos, todos em `bin/forge-changelog:42`.

| Guarda mutada | Resultado |
|---|---|
| `scripts/` fora da lista | morreu |
| `.githooks/` fora da lista | morreu |
| `migrations/` fora da lista | morreu |
| `stacks/` fora da lista | morreu |
| `templates/projeto/.githooks/` fora da lista | morreu |
| `tests/catraca.py` fora da lista | morreu |
| catraca casando por prefixo, não só o arquivo | morreu |

`tests/mutantes/v049-versao-escritor-unico-3.json`: os 8 mutantes morreram, entre eles o da linha alterada (`bin/forge-changelog:230`, nenhum caminho conta como tocado).

`bin/forge-mutante --cobertura --base 0e4dbca8f6aca0d32bc62d752d4567b9d335e97c`: a linha 230 sai como coberta pela spec antiga, editada neste diff; nenhuma condição mudada sem mutante.

### CI
Check-runs de 33f23a11: as 10 partes da suíte, as duas specs de mutação, instalação, catraca, teto de pulados e `bateria (suíte verde, falta parecer)` concluídos com sucesso. A suíte inteira e a mutação não rodaram localmente.

### Fora deste item
Os quatro recomendados do review e do parecer de segurança (caminhos que ainda faltam, nome com acento, submódulo ignorado, manifesto do plugin) já existiam antes deste diff; não repito como achado. Não achei bug novo.
