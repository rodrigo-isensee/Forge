---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-teste-soltar-prazo
commit: 60e4ad413071a4aebbdfb955a3b2a5cfc808c10f
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-25
---
# QA: v052, o teste do sinal no atalho espera o claude falso abrir (E900.237, PR 1768)

**Há afrouxamento real: não.** Comparado com a develop (base 555c989ee), o diff de teste só acrescenta 6 linhas: nenhuma asserção sai (52 para 53), os 15 testes seguem, nenhum vira pulado, nenhum prazo existente sobe e `scripts/` não muda.

- ci: 60e4ad413071a4aebbdfb955a3b2a5cfc808c10f verde

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E900.221: o sinal só sai depois de o claude falso abrir | `test_sinal_no_atalho_o_trap_mata_o_laco`, classes `Projeto` e `Forge` | sinal na janela anterior à abertura | passou |
| passa repetido sob carga | 100 voltas de cada classe | laço de repetição | 0 falhas em 200 |
| cai sem a guarda | cópias sem o `trap` ou sem o `kill` do grupo, nos dois atalhos | laço vivo depois do atalho | caiu nas 4 |
| a espera que estoura diz o que houve | claude falso que não registra a abertura | teto de 10 s | passou |
| os outros casos seguem iguais | contagem por AST na base e no head, `git diff --numstat` | módulo inteiro | passou |

## Cenários e resultado real
**Repetição (método real do teste, um processo por classe).** `Projeto`: 100 voltas, 0 falhas, 0,19 a 0,70 s. `Forge`: 100 voltas, 0 falhas, 0,40 a 1,36 s.

**Sem a guarda, em cópia descartável de cada atalho.**
- sem o `kill` do grupo em `parar_soltar`: erro `TimeoutExpired` no `p.wait(10)`, nas duas classes;
- sem `trap parar_soltar EXIT`: falha com "o laço seguiu no sono depois do atalho", nas duas classes;
- com um passo de 1 s antes do claude e sem o `trap`: falha do mesmo jeito, nas duas classes;
- trocado o `kill` do grupo por um só no líder: este teste não cai, e o vizinho `test_fechar_mata_o_laco_e_a_passada_em_curso_e_roda_a_final` cai nas duas classes ("o pid N do laço sobreviveu ao fechar"). O grupo tem quem o guarde.

**Espera que estoura.** A falha principal é `AssertionError: ... : o claude não abriu em 10 s`, nas duas classes, em cerca de 20 s. A limpeza de `abrir_em_grupo`, anterior ao diff, soma um erro `TimeoutExpired` do `p.wait(10)`; a mensagem do teste vem primeiro. Sem processo vivo nem sobra na pasta temporária do caso.

**Vermelho antes do verde.** A correção está no próprio teste, então reverter os arquivos fora de `tests/` não a prova. Prova por sonda, só na classe `Forge`: `gh` falso de 0,3 s e o sinal solto de 0 a 12 ms depois do fim dele, 200 voltas por versão.

```
BASE  Forge: voltas=200 falhas=9 min=0.51s max=20.92s total=310s   (quedas vistas: TimeoutExpired do p.wait(10))
HEAD  Forge: voltas=200 falhas=0 min=0.47s max=0.85s total=127s
```

Sem mirar a janela, o teste da base passou 100 voltas em cada classe: a queda antiga é rara e só a sonda dirigida a mostrou.

**Mutantes (`tests/mutantes/v052-teste-soltar-prazo.json`).** `bin/forge-mutante` não rodou aqui, em duas tentativas: "a máquina está acima do teto: CPU estrangulada no cgroup. Nada foi executado". Vale o check `mutação (specs do diff)` do CI no head, verde. As duas trocas da spec (o `kill` do grupo tirado de cada atalho) foram aplicadas à mão nas cópias acima e derrubaram o teste. `forge-mutante --cobertura --base 555c989ee` não lista condição sem mutante.

**CI no head 60e4ad413.** Check-runs concluídos e verdes, com as 10 partes da suíte, o teto de pulados e a mutação; os pulados são os de push na develop e a cobertura informativa.

**Carga (cgroup, `cpu.stat`, 4 núcleos).**
- início das voltas: `usage_usec 56615044440`, `nr_periods 148828`, `nr_throttled 134254`, `throttled_usec 31328963196`;
- fim das sondas: `usage_usec 61158825675`, `nr_periods 160188`, `nr_throttled 145598`, `throttled_usec 34199025943`.

Quase todo período da janela teve estrangulamento de CPU.

**Fora do que foi verificado.** O módulo inteiro e a suíte não rodaram aqui (vale o CI). `forge-check pr --previo`: não cumprido, por ordem. Acessibilidade e E2E: `n/a`, o diff não tem interface.
