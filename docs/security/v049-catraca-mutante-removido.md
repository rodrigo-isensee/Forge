---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-mutante-removido
commit: c5f08ffb70d9d69d742ed74e53ee455ca397ca8a
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-28
---
# Review de segurança: v049 (PR 1897, E1.4252)

Gatilhos: controle do Forge (catraca, check exigido do merge), analisador de entrada.

Lido: o diff do head `c5f08ffb` contra a base `28756934`, as regras vizinhas de `tests/catraca.py` e a validação e a cobertura de `bin/forge-mutante`.

- ci: c5f08ffb70d9d69d742ed74e53ee455ca397ca8a verde

afrouxamento real: não. A regra só acrescenta recusa, e a leitura das specs aperta (a vazia no head passa a sair como inválida). O rótulo é pedido só porque `tests/catraca.py` é protegido. A reprovação é por a regra não cumprir o que promete, não por enfraquecer controle.

## Achados
- A1 (bloqueante) tests/catraca.py:1201 · faixas só encostadas contam como o mesmo ponto: em `A and B`, o mutante de A sai e o de B, outra guarda, o "cobre". Passa com specs reais; o PR diz que não cobre outra guarda da mesma linha.
- A2 (bloqueante) tests/catraca.py:1201 · o mesmo `de` cobre sem olhar o ponto trocado: sai o mutante de uma guarda e fica o de outra, que já estava na base. É o 1º limite declarado, e é explorável: 579 mutantes reais nessa situação.
- A3 (recomendado) tests/catraca.py:1214 · mudar só um espaço ou comentário do trecho no alvo libera a retirada do mutante, com a guarda igual, e nenhuma outra regra acusa. Declarar o limite na docstring e no corpo do PR; fechar o caminho é cartão.

## Sondas
- S1 · tests/mutantes/t6t3-mensagem.json sem o mutante da guarda "o worktree tem de ser absoluto", com bin/forge-check igual · espera: barra R-QA · obtido: nenhuma violação (fica só o da guarda "o worktree tem de existir")
- S2 · tests/mutantes/lote-l08-e19.json sem o mutante da guarda "o tipo vem do brief", com bin/forge-check igual · espera: barra R-QA · obtido: nenhuma violação
- S3 · tests/mutantes/est-m12-atributos.json sem o mutante da guarda "valor recusa ponto e virgula", com bin/forge-check igual · espera: barra R-QA · obtido: nenhuma violação (ficam os dos outros caracteres)
- S4 · tests/mutantes/conferente-inconsistente.json sem o mutante da guarda "o nome do destino so de [a-z0-9-]+ (sem travessia)", com bin/forge-check igual · espera: barra R-QA · obtido: nenhuma violação

## Detalhe dos achados
**Caminho de ataque (A1 e A2).** Quem: o autor de um PR, pessoa ou agente. Como: apaga o mutante de uma das guardas da linha e deixa o da vizinha. O que ganha: a mutação do CI segue verde, a catraca não acusa, e um PR seguinte pode enfraquecer o teste daquela guarda sem mutante que o denuncie. O diff da spec mostra a retirada, mas é esse o silêncio que a regra existe para quebrar. Severidade: média nos dois. Dono: tech-lead. Esforço: P.

**Tamanho.** Nas specs do head, retirei em memória um mutante por vez, com o código igual, e apliquei a comparação da regra. De 15361 mutantes avaliados (fora os `equivalente`), 804 (5,2%) sairiam sem acusação embora nenhum outro mutante não equivalente mude o mesmo ponto: 225 por A1 e 579 por A2. Os números são da comparação, não de 804 execuções da catraca; executei as quatro sondas acima, em repositório temporário.

**Correção mínima.**
- A1: exigir sobreposição de verdade, `a < d and c < b`; encostar (`<=`) só vale quando uma das duas faixas é vazia (inserção).
- A2: o mesmo `de` só cobre quando o par (`de`, `para`) do head não estava nas specs da base, isto é, quando é substituto e não vizinho que já existia. A spec fora do diff já estava na base.
- Testes: um par `A and B` com trocas encostadas, nos dois sentidos, e dois mutantes de mesmo `de` com pontos disjuntos, um retirado. `test_outra_guarda_da_mesma_linha_nao_cobre` usa trocas separadas por ` && ` e por isso não pega A1.

Ensaiei as duas juntas, em memória: S1, S3, S4 e o par inverso de S1 passam a barrar, e os 22 testes da classe nova seguem verdes, inclusive os de realinhamento. Só com a de A1, S2 barra. Não medi falso positivo da correção nos 60 merges que o autor usou: cabe a ele repetir a medida.

Manter A2 como limite aceito, em vez de corrigir, é decisão do usuário (`R-DECISAO`), não do PR.

## As perguntas do brief
- **Um de dois mutantes no mesmo trecho:** explorável, é o A2. Quando os dois mudam o mesmo ponto, retirar um não tira a prova da guarda.
- **Mutante que vira `equivalente`:** não é retirada calada. Ele continua na spec, com justificativa obrigatória de 20 ou mais caracteres, à vista no diff. Variante menor: um `equivalente` que já existia noutra spec também cobre; são 9 casos reais.
- **Spec ilegível na base:** não achei saída calada. JSON quebrado, vazia, fora do UTF-8 e sem mutantes recusam, também quando o PR a conserta (`tests/test_catraca.py:1844`); falha do git levanta erro. A ilegível que o PR não toca não é acusada, e ele nada retira dela. No head, a ilegível não serve de cobertura.
- **Outras formas:** spec com a extensão trocada barra; guarda de código de controle analisável que muda de arquivo barra pela regra vizinha. Em script de shell, mudar de arquivo passa, e um mutante largo cobre os finos: já estão nos achados do QA (`docs/qa/v049-catraca-mutante-removido.md`), e não os repito.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Rodei só `tests.test_catraca.MutanteRemovido`: 22 testes, OK. Suíte e mutação valem pelo CI do head. Nenhuma ferramenta de varredura foi usada: a revisão foi leitura e sonda local.
