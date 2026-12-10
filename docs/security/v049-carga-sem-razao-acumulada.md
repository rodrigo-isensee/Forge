---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-carga-sem-razao-acumulada
commit: b6581bbfb424c2dca2d30a9f7d56a53c15ebe7c5
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-09
---
# Review de segurança: v049 E1.1227, PR 1369 (carga sem a razão acumulada do cgroup)

Escopo: diff 9e5c478d..b6581bbf (`hooks/agentes.py`, `tests/test_agentes_medida_cgroup.py`, `tests/mutantes/v049-carga-sem-razao-acumulada.json`, `tests/mutantes/v049-o7-medida-container.json`, `tests/mutantes/v049-o7-medida-container-3.json`, fragmento do changelog). Portão paralelo ao review e ao QA no mesmo head.

- ci: b6581bbfb424c2dca2d30a9f7d56a53c15ebe7c5 verde

Check-runs do sha lidos pelo `gh api .../commits/b6581bbf.../check-runs`: suíte 1 a 10/10, bateria (python 3.14), bateria (verificações longas), bateria (passos), bateria (pareceres), instalação, teto de pulados e árvore já provada concluídos com sucesso; os de push na develop e a cobertura informativa, pulados; só `catraca` e `catraca (conferência)` têm uma execução em falha, e são as que esperam o parecer ou o rótulo (G3).

## Gatilhos
Gatilhos: hook da catraca (`hooks/agentes.py`, teto de agentes R-TETO e admissão do pesado).

## Verificação
- **Teto de agentes sem burla:** a carga só entra no teto como medida ou não medida. `teto_adaptativo` (`hooks/agentes.py:231`) dá `nproc` para qualquer carga numérica e o padrão 3 só com None; 0.0 e `nproc` dão o mesmo teto. A mudança não cria valor novo: o ramo sem base passa de booleano a booleano, e o único None novo (2.º instante ilegível) aperta o teto, não afrouxa.
- **Recusa por carga e trava de memória iguais:** `carga_alta` (`hooks/agentes.py:223`) usa só a memória e o piso, intocados; `limites_do_cgroup` e o `FORGE_CARGA_LIVRE` não estão no diff. A recusa por carga real é a do `pesado.livre` (`hooks/pesado.py:185`): com `nr_throttled` subindo entre os instantes, segue 4.0 e não admite (`test_sem_base_a_razao_de_estrangulamento_pesa`). O que muda é só a razão acumulada parada, que deixa de prender (o defeito).
- **None, nunca 0:** `nr_throttled()` (`hooks/agentes.py:136`) sobe o erro e os dois instantes o capturam (`hooks/agentes.py:152` e `:164`); sem o campo, com valor não inteiro e sem o arquivo, a sonda local deu None nos três casos; o 2.º instante ilegível dá None (`test_sem_base_cpu_stat_ilegivel_no_segundo_instante_nao_mede`, CSR-M2 morto). `UnicodeDecodeError` é `ValueError`.
- **Espera no prazo:** 1 s (`hooks/agentes.py:133`), no máximo uma vez por processo com leitura legível (a 2.ª `medir` usa `_THROTTLED`) e só sem base gravada há menos de 60 s. Prazos: hook `agentes` 10 s no `hooks.json` e 8 s internos (`hooks/agentes.py:1803`), com `medir` e `calcular_teto` no mesmo processo (medido aqui: 1.0 s e 0.0 s); `vigia` no Stop, 10 s; `pesado` 300 s com espera de 240 s pelo relógio monotônico. Disparos simultâneos se serializam na trava e o 1.º grava a base, que os outros usam sem esperar.
- **Base gravada:** `cpu-anterior.json` já era lida e gravada antes; a forma e a idade seguem conferidas (`hooks/agentes.py:158`); quem forjar o arquivo já podia antes e, pelo item 1, não muda o teto.
- **Mutantes:** M5 e M8 da spec v049-o7-medida-container seguem o trecho novo e morrem (âncoras com uma ocorrência só); CSR-M1 a CSR-M3 morrem; os mutantes antigos da razão saem com o código, e o trecho apagado fica isento com motivo (AR-12 e AR-1 conferidos).

## Achados

## Sondas

## Detalhe dos achados
Sem achado. Nota, sem caminho de ataque: no `pesado`, `livre` roda sob `_maquina.trava()` (`hooks/pesado.py:526`), e a 1.ª medida sem base segura a trava da máquina por 1 s; se o 1.º instante for legível e o 2.º não, a base não se grava e cada volta espera de novo. O `cpu.stat` do sysfs não fica alternando e o prazo é pelo relógio; fica como observação, não achado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, `unittest` do módulo (21 testes, verdes), `forge-mutante` (M5, M8, CSR-M1 a CSR-M3, todos mortos), sondas locais de `cpu.stat` ilegível e cronometragem da `medir` real; check-runs do CI pelo `gh api`. Varreduras de segredo e de dependência não se aplicam (diff sem dependência nem credencial).
