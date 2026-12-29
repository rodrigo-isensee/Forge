---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-load-module-a
commit: ae2865a930c5b423f4611837ead3a1790c5e0e8a
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-29
---
# QA: v052, 19 módulos de teste sem o load_module() (E900.803)

Aprovado. Os 19 módulos têm os mesmos testes na base e no head, e a carga própria deles já não emite o aviso de obsoleto.

afrouxamento real: não. O diff só troca a forma de carregar; nenhuma asserção, teste ou pulo muda, os identificadores dos testes são os mesmos e a suíte do CI passa na base e no head.

- ci: ae2865a930c5b423f4611837ead3a1790c5e0e8a verde

Base da comparação: 452dacc90991d94bc382e593d6355266ce1d77e5.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E900.803: mesmo número de testes | descoberta por módulo, base e head, sem executar | 19 módulos | passou: 444 e 444, mesmos identificadores |
| E900.803: mesmo resultado | check-runs da suíte na base e no head | n/a | passou nos dois |
| E900.803: o aviso de obsoleto some | captura de aviso na importação de cada módulo | módulo que importa outro ainda não convertido | passou, com a ressalva abaixo |
| registro em `sys.modules` como antes | `tests/test_apoio_carregar.py` e roteiro comparado | nome repetido, falha ao recarregar | passou |

## Cenários e resultado real

### Contagem e aviso (importação, um módulo por processo, nenhum teste executado)
| Módulo (`tests/test_…`) | Testes base e head | Avisos base e head |
|---|---|---|
| anotar | 18 | 1 e 0 |
| anotar_historico_sem_decisao | 15 | 1 e 0 |
| arquivar_historico | 16 | 1 e 0 |
| autoria_clone | 30 | 1 e 1 |
| brief_gravar | 15 | 1 e 0 |
| citacao | 10 | 1 e 0 |
| decisao_a_mao_recusada | 17 | 1 e 1 |
| decisoes | 10 | 1 e 0 |
| forge_check_base_igual | 19 | 1 e 0 |
| forge_check_git_em_lote | 34 | 1 e 0 |
| forge_check_pr | 89 | 2 e 0 |
| forge_check_versao_livre | 15 | 1 e 0 |
| forge_check_versoes_citam | 18 | 1 e 0 |
| isencoes | 5 | 1 e 0 |
| parecer_fora_do_delta | 29 | 1 e 0 |
| pedido_fora | 20 | 1 e 1 |
| r_limites | 6 | 1 e 0 |
| selo_repositorio | 70 | 1 e 0 |
| teto_do_registro | 8 | 0 e 0 (carga em subprocesso, com avisos ignorados) |

O aviso que sobra em autoria_clone, decisao_a_mao_recusada e pedido_fora no head vem da linha 25 de `tests/test_selo_e_entrega.py`, importada por `tests/test_forge.py`; esse módulo não está no diff. Cargas feitas dentro de `setUpClass` ou de teste não aparecem na importação; a troca delas foi conferida no diff.

### Mesmo resultado
Base: os check-runs `suíte (push na develop, python 3.12)`, partes 1 a 10, estão em success no commit da base. Head: as partes 1 a 10 de `suíte (python 3.12)`, `instalação`, `bateria (python 3.14)` e `teto de pulados` estão em success. Localmente não rodei os 19 módulos: o brief limita a execução a `tests/test_apoio_carregar.py`.

### Nome repetido e falha ao recarregar
Nenhum nome que os 19 módulos registram no processo do teste se repete em `tests/` (o `fc` de teto_do_registro vive num subprocesso isolado). Um roteiro comparou o `load_module()` com o `carregar` em 8 cenários: 6 iguais (novo que falha, `SystemExit` e erro de sintaxe no recarregamento, interrupção, módulo que se substitui ou se remove do registro). Nos 2 restantes (dois arquivos no mesmo nome, com e sem falha) o retorno, a identidade do objeto e o registro são iguais, e só `__doc__` difere: o `carregar` o zera quando o segundo arquivo não tem docstring. Nenhum dos 19 módulos carrega dois arquivos sob o mesmo nome, então não há efeito; não vira achado.

### Vermelho antes do verde
```
vermelho: base=452dacc90991 head=ae2865a930c5 módulos=test_apoio_carregar (restrito por --modulos)
revertidos à base: changelog.d/v052-load-module-a.md, tests/apoio_carregar.py
test_arquivo_sem_extensao_ganha_o_nome_pedido_e_o_registro · H=ok · B=erro · prova (API ausente)
test_execucao_que_falha_mantem_o_modulo_que_ja_estava · H=ok · B=erro · prova (API ausente)
test_execucao_que_falha_tira_o_modulo_novo_do_registro · H=ok · B=erro · prova (API ausente)
test_nome_ja_registrado_executa_de_novo_no_mesmo_objeto · H=ok · B=erro · prova (API ausente)
test_o_registro_vale_ja_durante_a_execucao · H=ok · B=erro · prova (API ausente)
contagem: prova (API ausente)=5
```
No head, `python3 -B -m unittest tests.test_apoio_carregar`: 5 testes, OK.

### Mutação
A do CI, pelo brief: `mutação (specs do diff) (tests/mutantes/v052-load-module-a.json)` em pass no head. A lista cobre a única guarda nova (`tests/apoio_carregar.py:16`) nos dois sentidos.
