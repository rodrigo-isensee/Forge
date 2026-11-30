---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-semaforo-livre
commit: 4a40c34cf7abc00288630c0d82ae12f53c5b154d
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048 O7 PR1 (livre() do semáforo)

- ci: 4a40c34cf7abc00288630c0d82ae12f53c5b154d verde

Checks do PR 993 no Revisar-sha: bateria (passos, pareceres, python 3.14, verificações longas), instalação, árvore já provada, teto de pulados e suíte 1 a 5 de 5 verdes; as duas catracas esperam parecer.

## Critério → teste → resultado
O pedido não tem especificação de UX; as obrigações são as do brief (O7-SEMAFORO-PESADO): carga por núcleo < 0,75 e memória >= 6 GB, ou sem vez viva; sem medida não admite; admissão inalterada (o diff só acrescenta livre() e constantes).

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| sem vez viva admite sempre | test_sem_vez_viva_admite_mesmo_com_a_maquina_cheia, test_sem_medida_e_sem_vez_viva_admite | vivas=0, carga 40, sem medida | passou |
| ociosa admite | test_ociosa_com_vez_viva_admite | caminho feliz | passou |
| carga < 0,75 por núcleo | test_carga_no_limite_espera, test_carga_alta_com_memoria_sobrando_espera, test_a_carga_e_por_nucleo | 9/12 = 0,75 espera; 8,99 admite; divisão por nproc | passou |
| memória >= 2 + 4 GB | test_memoria_no_piso_mais_folga_admite_e_abaixo_espera | 6,0 admite; 5,9 espera | passou |
| sem medida com vez viva espera | test_sem_medida_com_vez_viva_espera | sem loadavg, sem meminfo, nproc 0 | passou |
| admissão não muda | diff lido: só adição em hooks/pesado.py (18 linhas) | n/a | passou |

## Vermelho antes do verde
Comando: bin/forge-testes --vermelho c6edfe252eb2 --modulos test_pesado_livre
```
vermelho: base=c6edfe252eb2 head=654fdd784600 módulos=test_pesado_livre (restrito por --modulos)
revertidos à base: changelog.d/v048-semaforo-livre.md, hooks/pesado.py
mantidos no HEAD: tests/mutantes/v048-semaforo-livre.json, tests/test_pesado_livre.py
(8 testes) H=ok · B=erro · prova (API ausente)
contagem: prova (API ausente)=8
```
Os 8 testes provam; nenhum cai no HEAD (python3 -m unittest tests.test_pesado_livre: 8 testes, OK).

## Mutantes
Comando: bin/forge-mutante tests/mutantes/v048-semaforo-livre.json. Um mutante por guarda (vivas<=0, o < da carga, piso mais folga, retorno sem medida):
```
M1 · morreu · hooks/pesado.py:172
M2 · morreu · hooks/pesado.py:179
M3 · morreu · hooks/pesado.py:179
M4 · morreu · hooks/pesado.py:177
```
Nenhum sobrevivente; a lista cobre todas as linhas de guarda do diff.

## Revalidação da volta 1 (delta 654fdd78..4a40c34c)
`forge-check parecer delta`: no domínio só `tests/mutantes/v048-semaforo-livre.json` e `tests/test_pesado_livre.py`; `hooks/pesado.py` não mudou (diff vazio).

- Teste novo `test_nproc_omitido_usa_o_nucleos_do_ambiente` (caminho nproc=None com FORGE_NPROC): M5 troca `nproc is None else nproc` e o teste o mata, então falha sem esse caminho.
- Mutantes por condição das linhas 176 e 177 (M5 a M8, sem tocar o return), rodados no head:

```
base=654fdd784600300e7ee37f54505c6ccc4a633da9 mb=654fdd784600300e7ee37f54505c6ccc4a633da9 rev=4a40c34cf7abc00288630c0d82ae12f53c5b154d
M1 · morreu · hooks/pesado.py:172
M2 · morreu · hooks/pesado.py:179
M3 · morreu · hooks/pesado.py:179
M4 · morreu · hooks/pesado.py:177
M5 · morreu · hooks/pesado.py:176
M6 · morreu · hooks/pesado.py:177
M7 · morreu · hooks/pesado.py:177
M8 · morreu · hooks/pesado.py:177
```
Nenhum `(erro)`: morreram por asserção. `python3 -m unittest tests.test_pesado_livre`: 9 testes, OK.
- CI do head: todos os checks concluídos e verdes (bateria, catraca, catraca (conferência), instalação, árvore já provada, suíte 1 a 5 de 5).
