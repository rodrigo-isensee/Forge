---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-afetados-varreduras
commit: d65fbc2e708da68419a7123c6cb7bbb22853866a
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-14
---
# QA: v049 (PR 1460, E1.2018: as classes de varredura no plano do forge-testes)

Head testado: d65fbc2e (o head remoto 6fcc6df6 só soma o parecer de review). Base a516d1ea. Primeira rodada: o diff inteiro (bin/forge-testes, tests/test_testes_tocados.py, specs v049-afetados-varreduras e -2, M20/M23 de v048-afetados-catraca-custo-3, changelog.d).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E1.1990: diff de tests/*.py ou spec leva as 4 varreduras a --listar e --afetados | VarredurasNoPlano.test_diff_de_spec_ou_de_teste_traz_as_quatro_varreduras | spec e teste; classe ou módulo, nunca os dois | vermelho na base, verde no head |
| Diff só de docs/ não traz as varreduras | VarredurasNoPlano.test_diff_so_de_docs_nao_traz_as_varreduras | fora do padrão (docs/) | verde; passa na base por ser guarda negativa, provada por M1 (morreu) |
| O corte acima do limite local mantém as varreduras e conta só a classe | VarredurasNoPlano.test_o_corte_do_plano_grande_mantem_as_varreduras | corte; contagem da classe (2) | vermelho na base, verde no head |
| A classe roda depois dos módulos, no unittest; o módulo segue em paralelo; só a classe | VarredurasNaExecucao.test_a_classe_roda_depois_dos_modulos_e_reprova | classe vermelha reprova (rc 1); classe irmã não roda | vermelho na base, verde no head |
| M20/M23 de v048 realinhados à guarda nova | spec v048-afetados-catraca-custo-3 (M20, M23) | grupo vazio; completa com -k | morreram |

## Cenários e resultado real
- Vermelho antes do verde (`bin/forge-testes --vermelho a516d1ea --modulos test_testes_tocados`, saída 0): `vermelho: base=a516d1eac3fc head=d65fbc2e708d módulos=test_testes_tocados (restrito por --modulos)`; `contagem: não prova (passa na base)=222; prova (asserção)=3; pulado=1`. As 3 que provam: VarredurasNaExecucao.test_a_classe_roda_depois_dos_modulos_e_reprova, VarredurasNoPlano.test_diff_de_spec_ou_de_teste_traz_as_quatro_varreduras e VarredurasNoPlano.test_o_corte_do_plano_grande_mantem_as_varreduras (H=ok, B=falha). O pulado (1) já vinha da base e não toca o diff.
- Cobertura (`bin/forge-mutante --cobertura --base a516d1eac3fc`): 10 linhas de guarda mudadas, todas com mutante declarado (bin/forge-testes:438, 440, 806, 812, 904, 905, 1668, 1669, 1670, 1690); a condição da base na linha 1665 vem isenta com justificativa (condição redundante, provada por M20 e M23 de v048). Nenhuma linha sem mutante.
- Mutantes (`bin/forge-mutante` nas 3 specs): saída 0; v049 M1, M2, M9, M3, M4, M5, M10, M6, M11, M8 morreram; v048 M17 a M23 morreram. Zero sobrevivente. A máquina tinha folga (load1/nproc 0.00); semáforo indisponível no sandbox, a rodada seguiu sem a vez, como o forge-mutante registrou.
- Afetados no PC (`bin/forge-testes --base a516d1eac3fc --afetados`): `dirigido (test_ambiente_git, test_changelog, test_forge_mutante.ConferirTodas, test_forge_mutante.SpecsDoForge, test_forge_testes, test_forge_testes_corte_barato, test_hooks_volta_corpus, test_reval_delta.Guarda, test_semaforo_rodada, test_testes_tocados)`: 429 testes em 7 módulos em paralelo, mais 13 das classes de varredura pelo unittest; `forge-testes: verde: testes e catraca`. As 4 varreduras estão no plano, como o item pede.
- Bordas lidas no diff: `contar_testes` com `test_x.Classe` conta só a classe; `comando_dirigido` cai no unittest quando há classe (suite-partes só aceita módulo); vários comandos, e o primeiro código não nulo (inclusive sinal negativo) reprova; plano dirigido sem módulo (só catraca) não roda comando. Sem defeito achado.
- Janela de carga: cgroup sem `cpu.pressure`; `cpu.stat` ao fim das rodadas: `throttled_usec 33279270078` e `nr_throttled 674701` (contador acumulado do cgroup, sem leitura de início). Tempos de parede: vermelho 164 s, afetados 176 s; sem prazo estourado nem sem-veredito.
- Fora do domínio: nada de UI, API ou acessibilidade neste item; sem gatilho de segurança.
- ci: d65fbc2e708da68419a7123c6cb7bbb22853866a verde
- suíte: bateria do CI no mesmo sha (partes 1 a 10 verdes); no PC só afetados rc=0 módulos=test_ambiente_git,test_changelog,test_forge_mutante,test_forge_testes,test_forge_testes_corte_barato,test_hooks_volta_corpus,test_reval_delta,test_semaforo_rodada,test_testes_tocados
