---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-medir-maquina-tmp-orfao
commit: 321a4749965a0b925424dc9cfa0760b26c89cdea
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-18
---
# QA: v049 medir-maquina-tmp-orfao (E1.2877, PR 1596), 1.ª rodada

afrouxamento real: não. O diff só acrescenta um ramo de limpeza (`try/except OSError` com `unlink` e `raise`) em `aparar`, sem remover nem estreitar guarda; nenhum teste ou invariante foi afrouxado.

- ci: 321a4749965a0b925424dc9cfa0760b26c89cdea verde

CI lido com `gh pr checks 1596` no head: suíte 3.12 partes 1 a 10, python 3.14, instalação, pareceres, passos, verificações longas, mutação (lista e spec do diff), teto de pulados, catraca (conferência) e árvore já provada, todos pass. Pendentes só `bateria (espera parecer)`, que espera este parecer.

## Escopo testado
Diff inteiro contra a develop (4 arquivos): `hooks/medir-maquina.py` (aparar), `tests/test_hook_medir_maquina_relogio.py` (classe nova com 2 testes), `tests/mutantes/v049-medir-maquina-tmp.json`, fragmento de changelog. Plano nascido do título do pedido: com a troca recusada o hook sai 0, sem saída, sem `.tmp`, medidas intactas.

## Achados

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Troca recusada: hook sai 0, stdout e stderr vazios, sem `.tmp`, medidas intactas | `MedirMaquinaTmpOrfao.test_troca_falha_dentro_do_hook_sai_0_sem_saida_e_sem_tmp` (subprocesso real, `os.replace` falha, arquivo acima do teto) | permissão/falha de E/S na troca; arquivo no limite acima de `TETO_BYTES` | passou |
| `aparar` apaga o `.tmp` e propaga o erro (sem except mudo) | `test_troca_falha_em_aparar_propaga_o_erro_e_apaga_o_tmp` | erro da troca chega a quem chamou | passou |
| Sem regressão no relógio (I-291, I-293) | 2 testes existentes da classe `MedirMaquinaRelogio` | intervalo, data no futuro | passou |

## Cenários e resultado real
- Teste afetado local: `python3 -m unittest tests.test_hook_medir_maquina_relogio` → `Ran 4 tests ... OK`.
- Vermelho antes do verde (`bin/forge-testes --vermelho origin/develop --modulos test_hook_medir_maquina_relogio`): `vermelho: base=573b5309bf60 head=321a4749965a`; revertidos à base `changelog.d/...`, `hooks/medir-maquina.py`; os 2 testes novos `H=ok · B=falha · prova (asserção)`; os 2 antigos `não prova (passa na base)` (esperado, não são novos). Contagem: prova=2.
- Mutantes (`bin/forge-mutante tests/mutantes/v049-medir-maquina-tmp.json`, `spec=975a4a22e677`): as 3 guardas morreram: `hooks/medir-maquina.py:76` (classe da exceção trocada), `:77` (unlink removido) e `:77` (raise trocado por return). Cobertura: `bin/forge-mutante --cobertura --base 573b5309...` sem condição Python mudada sem mutante (o ramo novo é um `except`, coberto pelos 3).
- Sem contrato de API, sem tela: acessibilidade e E2E de navegador não se aplicam.
- Observação não bloqueante: se o próprio `unlink` falhar (`.tmp` já sumido), a exceção do `unlink` substitui a original; ainda é `OSError` e o hook segue saindo 0, então o efeito observável não muda.
- Janela de carga (sem `cpu.pressure` no cgroup; `cpu.stat` lido): a rodada dos mutantes ficou entre 1 e 2 minutos, a máquina com load1/nproc 0.00 no início dela e 1.00 antes (a 1.ª tentativa de mutantes foi recusada pelo teto e repetida com a máquina folgada).
