---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-testes-fechar-rapidos
commit: 3f1fb20aec6fabfb274ee6e4e71c65bd60962170
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-31
---
# Review: v052, PR 2064 (E900.1535 e E900.1550, parecer da E900.1547)

## Achados
- A1 (recomendado) tests/apoio_forge_fechar_rapido.py:44 · repete o `copiar_modelo` de `tests/modelo_git.py:67` (guarda por chave, pasta temporária, limpeza no fim, falha não guardada). Sugestão: usar o existente com a chave `(chave, montar, _retrato)` e deixar aqui só o retrato, a troca do `origin` e o índice relido

## Parecer
Aprovado, com um recomendado. O ganho existe, é modesto e paga o código novo. Nenhum teste perdeu verificação.

afrouxamento real: não. Nos dois módulos, nenhuma linha de `def test_` nem de `self.assert` entrou ou saiu; os testes continuam 115 e 77. O `bin/forge-fechar`, os pesos e a catraca não estão no diff. Os falsos mudam só na primeira linha.

### O ganho paga o código?
Sim. Por módulo, uma rodada do CI não prova: em 16 rodadas verdes sem esta mudança (develop e outros PRs), o `test_fechar` foi de 165 s a 298 s, média de 240 s, e o `test_fechar_automatico` teve média de 374 s. Os 295,6 s usados como "antes" estão no alto dessa faixa, então a queda pela metade exagera o ganho.

A família inteira dá sinal melhor, porque os outros módulos `test_fechar*` e `test_mescla*` também herdam o ambiente. Para descontar a máquina, comparei o tempo dela com o do resto da suíte na mesma rodada:

| Medida | 16 rodadas sem a mudança | este head |
| --- | --- | --- |
| Família, soma dos tempos | média de 2441 s | 1831 s |
| Família dividida pelo resto da suíte | 20,5% a 23,3%, média de 22,1% | 18,7% |

O head fica fora da faixa das 16. Descontada a máquina, são uns 330 s a menos somados nas dez partes, perto de 15%, o que combina com os 11% a 18% da medida local do autor. É uma rodada só deste lado: a confirmação vem das próximas da develop.

Medida do `setUp` nesta cópia, 25 pares intercalados, mediana: de 0,089 s para 0,016 s na classe `Fechar` e de 0,137 s para 0,042 s na `Automatico`.

### O apoio é simples? O corpo diz o que falta medir?
- São 72 linhas com três funções curtas, e a docstring diz o que o retrato não vê e deve ir na chave. A parte que guarda e copia o modelo já existia na suíte (A1). É estrutura, não defeito: não bloqueia (`R-REVIEW`).
- O corpo diz que o CI é uma rodada de cada lado, traz a medida local, o critério de reversão e o que não rodou. Cabe acrescentar que o "antes" do `test_fechar` está no alto da faixa da develop.

### A volta anterior
- O modelo respeita o ambiente do teste: ambiente, config global, `git` do PATH e método `git` entram na chave. O teste com `GIT_DEFAULT_HASH=sha256` confere o formato do repositório copiado.
- O apoio carrega também como `tests.<módulo>`: os testes abaixo rodaram nesse modo.
- Cada cópia aponta para o remoto dela, e o modelo sem o remoto esperado falha em vez de ligar a cópia a outro repositório.

### O PR 2066
O texto deste PR continua valendo: ele afirma que o `bin/forge-fechar` não muda aqui, o que segue verdadeiro. As duas branches juntam sem conflito de texto, e esta também junta com a develop. O teste novo do 2066 não foi rodado sobre esta mudança; o CI de quem entrar por último o cobre.

### Provas
- `python3 -m unittest tests.test_apoio_forge_fechar_rapido`: 16 testes, `OK`.
- `python3 -m unittest` com a classe `tests.test_fechar.Fechar` e dois testes de `tests.test_fechar_automatico.Automatico`: 117 testes, `OK`.
- Os 14 mutantes valem pelo check de mutação do CI neste head, verde; não rodei a mutação aqui.
- Checks do commit revisado: concluídos e verdes, fora os status que esperam os pareceres. Os pulados são os jobs só do push na develop e a cobertura informativa.

- ci: 3f1fb20aec6fabfb274ee6e4e71c65bd60962170 verde
