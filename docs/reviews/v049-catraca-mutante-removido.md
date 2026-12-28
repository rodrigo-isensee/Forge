---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-mutante-removido
commit: c5f08ffb70d9d69d742ed74e53ee455ca397ca8a
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-28
---
# Review: v049, a catraca acusa o mutante retirado (PR 1897, E1.4251)

## Achados
- A1 (bloqueante) tests/catraca.py:1201 · o `<=` faz duas trocas só encostadas contarem como o mesmo ponto: sai o mutante de uma guarda, fica o da guarda vizinha, e a regra se cala. Reproduzido com specs reais; contraria o requisito e o corpo do PR, que diz não cobrir outra guarda da mesma linha.
- A2 (recomendado) tests/catraca.py:1201 · mesmo trecho com troca em outro ponto conta como cobertura: há 657 pares assim nas specs de hoje. A instrução do item aceita "mesmo arquivo e trecho" e o PR declara o limite, mas a prova da outra guarda some calada.
- A3 (recomendado) tests/catraca.py:1239 · a busca nas specs fora do diff se repete a cada mutante descoberto: 515 specs citam bin/forge-check, e os merges com um acusado levaram de 71 a 101 s na máquina carregada; o job tem teto de 10 min. Guardar o resultado por arquivo resolve.

## Sondas
- S1 · t6t3-mensagem.json sem o mutante "o worktree tem de ser absoluto", bin/forge-check igual · espera: barra R-QA · obtido: nenhuma violação
- S2 · lote-l08-e19.json sem o mutante "o tipo vem do brief", bin/forge-check igual · espera: barra R-QA · obtido: nenhuma violação
- S3 · mp1311-pre-envio-fabrica.json sem o mutante "testes afetados só no codigo", bin/forge-check igual · espera: barra R-QA · obtido: nenhuma violação

## Parecer
Reprovado por um defeito, o A1. O resto do desenho está certo e o conserto é de uma linha, com teste. Quem revisou não escreveu o código.

- ci: c5f08ffb70d9d69d742ed74e53ee455ca397ca8a verde

**afrouxamento real: não.** A regra só acrescenta recusa. A leitura comum das specs também aperta: a ausente continua pulada e a vazia passa a sair como inválida. O rótulo é pedido só porque `tests/catraca.py` é arquivo protegido.

**A1, em detalhe.** Em `isabs(x) and isdir(x)`, um mutante tira `isabs(x) and ` e outro troca `isdir(x)`. A faixa do primeiro acaba onde a do segundo começa, e `a <= d and c <= b` aceita o encosto. Nas specs do head, 226 mutantes de 15420 sairiam calados só por isso.

- Correção: com as duas faixas não vazias, exigir sobreposição (`a < d and c < b`); encostar só vale quando uma delas é vazia, que é a inserção.
- Teste: duas guardas vizinhas com trocas encostadas, retirando uma de cada vez. O teste atual da mesma linha usa trocas separadas por ` && ` e não pega o caso.
- Ensaio em memória: as três sondas passam a barrar e os 22 testes da classe nova seguem verdes.

**A2 e o parecer de segurança.** A revisão de segurança (`docs/security/v049-catraca-mutante-removido.md`) achou o mesmo A1 e trata o A2 como bloqueante. Aqui ele é recomendado porque o PR cumpre a letra da instrução. A divergência é de gravidade, não de fato: o bloqueio da segurança vale, e manter o limite no lugar de corrigir é decisão do dono. As contagens diferem porque lá se contam mutantes e aqui, pares.

**Medida do autor, refeita.**

| Amostra | Regra | Merges | Acusados |
|---|---|---|---|
| 15 sorteados dos 60 mais recentes que editam ou apagam spec | do PR | 15 | 0 |
| 25 sorteados dos 227 anteriores | do PR | 25 | 2 |
| Os 60 mais recentes | com a correção do A1 | 60 | 0 |
| Os mesmos 25 anteriores | com a correção do A1 | 25 | 2 |

A medida do autor se confirma nos recentes, e a correção do A1 não criou acusação nova. Os dois acusados (PRs 1153 e 1598) são os mesmos nas duas regras: o mutante foi reapontado para outro ponto ou arquivo e o trecho antigo ficou no código. É o que a instrução manda acusar, mas os PRs eram manutenção de spec. O critério de reversão, dois PRs legítimos barrados, pode ser atingido; vale o autor citar isso no corpo.

**Segunda spec: justificada.** `tests/mutantes/v049-catraca-mutante-removido-2.json` é arquivo novo, não realinhamento, e por isso saiu da lista literal da instrução. São 19 mutantes e a ferramenta aceita até 16 por spec; o nome com `-2` é a convenção do papel. Não esconde nem altera prova de outro item.

**Tamanho: dentro do teto.** Um comportamento só. `tests/catraca.py` tem 69 linhas somadas e 7 retiradas, 76 no total mesmo contando a pasta de testes, que a regra deixa de fora.

**Testes.** `tests.test_catraca.MutanteRemovido`: 22 testes, OK. A suíte e a mutação são as do CI deste commit.

**Não verificado.** A correção sugerida pela segurança para o A2 não foi medida contra os merges. O tempo do A3 é da máquina carregada, não do CI.
