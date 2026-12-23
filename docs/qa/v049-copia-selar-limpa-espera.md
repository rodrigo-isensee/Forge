---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-selar-limpa-espera
commit: dced07076f35102fde23e8419351ac94ba36ae53
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 1
data: 2026-12-23
---
# QA: v049, `deps --selar` apaga a espera recusada ou repetida (E1.3445, E1.3458, PR 1679)

Afrouxamento real: não. O diff não tira regra, hook, catraca nem proteção de teste. O PR tem o rótulo `afrouxa-regra` (posto em 23/12 15:31 UTC pela conta do dono), e o corpo dele diz que não há afrouxamento.

Reprovado por um defeito provado: uma espera íntegra é apagada quando um erro de sistema atinge uma subpasta dela. Os critérios do caminho comum passaram.

- ci: dced07076f35102fde23e8419351ac94ba36ae53 verde

## Achados
- A1 (bloqueante) bin/forge-copia:477 · espera íntegra apagada por erro de sistema: `manifesto()` engole o `OSError` da subpasta, a recusa sai como "não bate" e a linha 984 a trata como conteúdo; a P4.1 manda o `OSError` ficar. Reproduzido com EMFILE em `dm/@x`. Corrigir: subir o erro, com teste.
- A2 (recomendado) bin/forge-copia:884 · o apagar que cai no meio já pode ter tirado o `registro.json`: a rodada seguinte lê "em escrita", não imprime nada e a sobra segura disco sem aviso. Reproduzido com subpasta sem permissão. Corrigir: tirar o `registro.json` por último ou cobrir nos prazos.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 recusada pelo conteúdo sai | `LimpaEspera.test_recusada_pelo_conteudo_sai` | esquema, JSON quebrado, JSON fundo | passou |
| CA-2 repetida sai, modelo e âncora ficam | `LimpaEspera.test_repetida_sai_e_o_modelo_e_a_ancora_ficam` | 2.ª espera da chave | passou |
| CA-3 nome fora do padrão, em escrita e chave só com um dos dois ficam | `test_fica_o_que_ainda_nao_se_decide`, `test_so_com_o_modelo_ou_so_com_a_ancora_fica` | nome com 15 hex e maiúsculas | passou |
| CA-4 erro de sistema fica | `test_fica_o_que_ainda_nao_se_decide`; à mão | arquivo que falta, FIFO, subpasta | falhou na subpasta (A1) |
| CA-5 apaga sem seguir link | `test_link_nao_e_seguido`, `test_pasta_das_esperas_trocada_por_link_no_meio`; à mão | link dentro, espera que é link | passou |
| CA-6 a que não sai não para a rodada | `test_falha_ao_apagar_uma_nao_para_as_outras`, `test_arvore_funda_de_verdade_nao_para_as_outras`; à mão | 4000 níveis, permissão | passou, com a ressalva A2 |
| CA-7 `--seco` não escreve e diz o que apagaria | `test_seco_diz_o_que_apagaria_e_nao_escreve`; à mão | chave repetida na mesma rodada | passou |
| CA-8 rodada de um projeto não toca a espera de outro | `PorProjeto.test_rodada_num_projeto_nao_apaga_a_espera_do_outro` | duas casas | passou |
| CA-9 mutante por guarda e fragmento | CI; `changelog.d/v049-copia-selar-limpa-espera.md` | n/a | passou |

## Cenários à mão
Só em pastas temporárias, com `HOME` próprio; o estado real de `~/.forge-contrib` não foi tocado. A sessão é root: para a permissão valer, o `deps --selar` rodou com `setpriv` sem `dac_override` e `dac_read_search`.

| Espera | `--seco` | Sem `--seco` | O que ficou |
|---|---|---|---|
| íntegra | `promoveria` | `promovida` | virou modelo |
| repetida | `; apagaria` | `; apagada` | saiu |
| recusada (registro fora do esquema), com links para pasta marcador e arquivo de fora | `; apagaria` | `; apagada` | saiu; o alvo dos links intacto |
| em escrita (sem `registro.json`) | nada | nada | ficou |
| nome fora do padrão | recusa, sem apagar | igual | ficou |
| nome válido que é link ou arquivo | `NotADirectoryError`, sem apagar | igual | ficou, também na rodada seguinte |
| subpasta 555 em espera recusada | `; apagaria` | `não consegui apagar (PermissionError)` | sobrou só `dm/`; rodada seguinte muda (A2) |
| subpasta 000 em espera íntegra | `não bate ...; apagaria` | `não consegui apagar (PermissionError)` | sobrou só `dm/`; rodada seguinte muda (A1 e A2) |
| íntegra, `os.listdir` de `dm/@x` falhando com EMFILE (gancho) | não rodado | `não bate ...; apagada`, saída 0 | nada: a espera íntegra foi perdida (A1) |

O `--seco` não escreveu nada em nenhuma rodada (fotografia de caminhos, modos, mtimes e bytes igual antes e depois).

A1: gancho da reprodução, no molde do `Promover.gancho`: trocar `os.listdir` por uma função que levanta `OSError(errno.EMFILE)` quando o fd é o de `dm/@x`. O teste que falta: com esse erro, a espera continua no lugar e a linha não diz `apagada`. O corpo do PR já declara o comportamento; o critério de reversão dele (espera íntegra apagada) é atingido por ele. Dono: `tech-lead`.

## Vermelho antes do verde
`bin/forge-testes --vermelho 4a1ecb57dcc7cbfe71212c769d666bd457d1c10c --modulos test_forge_copia_deps`, saída 0:

```
vermelho: base=4a1ecb57dcc7 head=dced07076f35 módulos=test_forge_copia_deps (restrito por --modulos)
revertidos à base: bin/forge-copia, changelog.d/v049-copia-selar-limpa-espera.md
contagem: não prova (passa na base)=104; prova (asserção)=13
```

Dos 10 testes novos, 8 provam. `test_fica_o_que_ainda_nao_se_decide` e `test_so_com_o_modelo_ou_so_com_a_ancora_fica` passam na base, como esperado: guardam o que não muda.

## Mutação (CI do PR)
Lida nos logs dos três jobs do head (merge de teste `041b3bec`, pais `c2333d47` e `dced0707`):

| Spec | Mutantes | Resultado |
|---|---|---|
| `tests/mutantes/v049-copia-selar-limpa-espera.json` | 8 | todos morreram (um por erro do teste) |
| `tests/mutantes/v049-copia-selar-limpa-espera-2.json` | 8 | todos morreram |
| `tests/mutantes/v049-copia-selar-limpa-espera-3.json` | 3 | todos morreram (um por erro do teste) |

`bin/forge-mutante --cobertura --base 4a1ecb57` lista as 8 linhas de guarda mudadas como cobertas. A linha do A1 não mudou no diff, por isso nenhuma spec a alcança.

## Resto
Acessibilidade: não se aplica (ferramenta de linha de comando). Suíte: não rodada à mão; vale o CI do head. Arquivo em `docs/qa/bugs/` não criado: o brief limita o commit ao parecer.
