---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-agente-preso-texto
commit: 2abd075f99129c283b4f2ad55de4029a60bac5e0
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-10
---
# QA: v049-agente-preso-texto

- ci: 2abd075f99129c283b4f2ad55de4029a60bac5e0 verde

## Escopo
Diff contra a base ecbe080f (E1.1487, P3 do AGENTE-PRESO-ESPERANDO-SHELL): só texto. `skills/qa-testing/comandos.md` (+5), `skills/esperar-estado/SKILL.md` (regra 3 sem a parentética do código 8; regra 4 com ponteiro), `skills/esperar-estado/envio-longo.md` (seção nova), `tests/config.json` (invariante e `porque`) e o fragmento `changelog.d/`. Sem código de produção; sem spec de mutantes.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Nenhuma regra antiga apagada (diretriz 25) | leitura do diff de `SKILL.md` | as 2 linhas removidas (regras 3 e 4) voltam inteiras: a parentética do código 8 (fonte `gh pr checks --help`, "Additional exit codes") está em `envio-longo.md:7`; a regra 4 só ganhou o ponteiro para `qa-testing/comandos.md` e "sem pgrep -f" | passou |
| Invariante novo cai sem o texto | contagem das duas frases na base e no head de `comandos.md` | base=0, head=1 para "o laço casa consigo e nunca sai" e "Toda espera em primeiro plano tem teto de 170 s" | passou (cai na base) |
| Sem trava que leia grafia de comando | `grep` em `tests/`, `bin/`, `hooks/`, `skills/` por "pgrep" e pela fonte do código 8 | nenhum teste ou script lê a grafia dos comandos citados no texto; a fonte do código 8 só aparece em `envio-longo.md`; `tests/config.json` segue JSON válido | passou |
| O texto não manda usar `pkill -f` (A9) | `grep pkill` em `skills/qa-testing`, `skills/esperar-estado` e no fragmento | zero ocorrências; o texto manda encerrar só pelo id da tarefa lançada | passou |
| Teto de 170 s coerente com a regra 2 | leitura | mesmo número da regra 2 de `esperar-estado` | passou |

## Provas
- Vermelho antes do verde: as duas frases do invariante não existem em `comandos.md` na base ecbe080f (contagem 0) e existem no head (1); o invariante falha sem o texto. Verificado por `git show` da base com `grep -c -F`, sem rodar a suíte (fora do escopo do brief).
- Sem mutação: não há código de guarda no diff.
- CI do head 2abd075f (`gh pr checks 1393`): todos os checks concluídos e verdes, suíte em 10 partes inclusa, fora `bateria (espera parecer)`, que aguarda este parecer.
- Janela de carga: não se aplica (sem velocidade nem E2E).
