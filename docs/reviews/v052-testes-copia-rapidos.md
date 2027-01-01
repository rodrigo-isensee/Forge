---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-testes-copia-rapidos
commit: 2386efb52e1191e713ae65f0b44da9dea6718e33
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-31
---
# Review: v052 E900.1527, os dois módulos lentos do forge-copia (PR 2060)

## O ganho no CI
Medido nas anotações `forge-tempos` da tentativa 1 da rodada 53045605999, no head revisado. A tentativa 2 copiou os jobs da suíte sem as anotações e não traz medida nova.

| Módulo | Tabela | Este PR | Diferença |
| --- | --- | --- | --- |
| `test_forge_copia_varrer` | 197 s | 136,0 s | -61 s (31%) |
| `test_forge_copia_deps` | 187 s | 172,1 s | -15 s (8%) |
| Os dois | 384 s | 308,1 s | -76 s (20%) |

O tempo bruto sozinho não prova o ganho, porque a máquina varia muito. Em 33 rodadas verdes sem este PR, o `varrer` foi de 112 a 268 s (mediana 169) e o `deps`, de 97 a 237 s (mediana 182). Em 8 das 33, a soma dos dois ficou abaixo da deste PR.

Por isso o tempo também foi comparado com o das outras unidades da mesma parte, na mesma rodada, nas 21 rodadas da base com a divisão de hoje:

| Módulo | Razão na base: menor e mediana | Este PR | Ganho contra a mediana |
| --- | --- | --- | --- |
| `test_forge_copia_varrer` (parte 8/10) | 0,138 e 0,142 | 0,127 | cerca de 11% |
| `test_forge_copia_deps` (parte 7/10) | 0,162 e 0,173 | 0,129 | cerca de 25% |

Nos dois módulos este PR tem a menor razão das 22 rodadas. O ganho aparece. É uma rodada só deste PR: o tamanho exato ainda pode mudar. O ganho maior é o do `deps`, ao contrário do que o tempo bruto sugere.

**A tabela sem o tempo de depois:** basta entrar no próximo corte. O texto do corte 3 diz onde o número se lê e não promete valor. No próximo corte, use a mediana de várias rodadas da `develop`, não esta rodada só.

## O que foi conferido
- **Bytecode só com o script igual:** o filho lê os dois arquivos e compara todos os bytes; data e tamanho não contam. Com um byte trocado, mesmo tamanho e mesma data, ele compila o script novo (S1). O bytecode fica numa pasta temporária do processo de teste, que sai no fim dele.
- **Mesmo programa:** código de saída, saída e erro iguais aos do comando direto em sete chamadas (S2).
- **O comando real segue provado:** `tests/test_forge_copia.py` não mudou. No módulo `deps`, seguem com `python3 -I forge-copia` direto o `varrer --selar --seco`, dois lançamentos de `deps --selar` e três de `clone`. O `BaseVarrer.copia` já passava por um lançador (`runpy`, com o `/proc` do teste) antes deste PR, e o `/proc` do teste continua carregado antes.
- **Um teste não depende do outro:** cada teste recebe uma cópia nova da árvore guardada e uma cópia profunda dos atributos, e apaga a sua no fim; a guarda é por classe e não passa para subclasse. As nove classes do `deps` com o apoio passaram em ordem inversa, 169 testes (S3).
- **Mesmos testes:** o diff dos dois módulos não tira nem muda teste ou asserção.
- **Só o que mudou:** seis arquivos, todos de teste, documentação e fragmento; `bin/` não muda. Zero linha de código pela contagem da H1. Termos neutros.
- **Nome da espera:** agora é o mesmo nos testes de uma classe, dentro de uma rodada. O corpo do PR o diz.

## Achados
- A1 (recomendado) tests/apoio_forge_copia_rapido.py:28 · nenhum teste do `deps` cobre o ramo do script alterado: com ele trocado por saída 99, os 141 testes de sete classes passam (S4). O ramo está certo hoje (S1). Sugestão: teste de paridade e de um byte trocado, como o do apoio do forge-check, com mutante.

## Sondas
- S1 · cópia do forge-copia com um byte de texto trocado, mesmo tamanho e mesma data, `--help` pelo lançador · espera: a saída da cópia alterada · obtido: igual à do comando direto sobre a cópia, diferente da do original
- S2 · `--help`, sem argumento, `nao-existe`, `clone`, `limpar`, `deps --selar --seco` e `varrer --seco`, direto e pelo lançador · espera: mesmo código, saída e erro · obtido: iguais nas sete
- S3 · as nove classes do `deps` que usam o apoio, em ordem inversa · espera: OK · obtido: 169 testes, 0 falhas, 0 erros, 0 pulados
- S4 · sete dessas classes com `objeto = compile(...)` do lançador trocado por `raise SystemExit(99)` · espera: algum teste reprova · obtido: 141 testes OK, o mutante sobrevive

## Parecer
**Aprovado.** O ganho aparece, os testes provam o mesmo e não há nada a mudar antes do merge. O A1 é recomendação e não devolve o PR.

As sete classes da S4 são parte das nove da S3 e rodaram uma vez só, já com o ramo trocado, que nenhuma delas alcança. O módulo `varrer` não foi rodado na cópia: a prova dele é a do CI. A mutação também não: vale o check do CI no mesmo head.

afrouxamento real: não. Nenhum teste, asserção, trava ou regra sai, e `bin/forge-copia` não muda. O que muda é o modo de lançar o filho em parte dos testes, com o mesmo resultado (S2) e com o comando direto ainda exercido.

- ci: 2386efb52e1191e713ae65f0b44da9dea6718e33 verde

No CI do head, as dez partes da suíte, a mutação da spec do diff, a instalação e `catraca (conferência)` estão verdes; pendentes, só `pareceres` e `bateria (espera parecer)`, que esperam os pareceres.
