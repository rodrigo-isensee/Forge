---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-versao-marca-doutor
commit: 2bed7b2de36e9a05d8f80df0312c9c610b486ea0
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-22
---
# Review de segurança: v049 (PR 1656, PR-1b2, `patch_sem_guarda` no cache do doutor)

Etapa E1.3348, revalidação da volta 1. O único achado da rodada anterior (A1) está fechado e o delta não traz achado novo.

Delta lido: `42b332d49..2bed7b2de` (`bin/forge_versoes.py` e `hooks/doutor.py`), mais os testes e os mutantes que o provam. O resto do parecer anterior segue valendo e está no git (`b886e1e03`).

CI do head `2bed7b2de` conferido: tudo verde, com as dez partes da suíte, a instalação e a mutação das duas specs; pendente só `bateria (espera parecer)`. Rodei aqui os 48 testes da classe `PatchSemGuardaNoCache` e de `tests/test_versoes_marca_sem_guarda.py` (verdes) e sondas próprias.

## Gatilhos
Gatilhos: controles do Forge (`hooks/doutor.py`), parse de entrada da rede (`ls-remote`)

## Achados anteriores
- **A1 (V1.1d (c)), fechado.** O doutor passa a `ultima` que vai gravar (`hooks/doutor.py:104`), e `patch_sem_guarda` dá `false` se a da sua saída for outra (`bin/forge_versoes.py:156`). Testes: `tests/test_doutor.py:1745` (a sonda S1) e `tests/test_versoes_marca_sem_guarda.py:216`. Há mutante para a comparação e para o argumento passado pelo doutor, com a mutação verde no CI.

## O que conferi no delta
- **Sonda S1 repetida**, com o git real e um repositório local que muda entre as duas consultas: `ultima` 0.50.3 com `patch_sem_guarda` `false` (antes, `true`).
- **Variantes da S1:** tag nova com marca, tag nova sem marca e todas as tags apagadas entre as consultas dão `false`. Sem mudança e com tudo marcado, segue `true`; sem mudança e com a `ultima` sem marca, `false`.
- **`ultima_esperada` omitida mantém o comportamento de antes:** 40.000 saídas sorteadas (versão repetida, sha trocado, tag anotada, consulta com falha, versão atual ilegível) dão o mesmo resultado no código de antes e no de agora, com o parâmetro omitido ou `None`.
- **Só aperta:** nas mesmas saídas, com a `ultima_esperada` presente, o resultado só é `true` quando já era `true` e a `ultima` é a mesma. O erro devolvido não muda.
- **Sem desvio da comparação:** o doutor só chama com o estado `defasada`, em que a `ultima` é sempre uma versão (`bin/forge_versoes.py:235-237`), nunca `None`.
- **Tag intermediária que muda entre as consultas, com a mesma `ultima`** (por leitura): o registro fica igual ao que a 2.ª consulta daria sozinha, com `ultima` e marcas da mesma saída, como pede V1.1d (c). Sem achado.

## Achados

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito. V1.1h continua com o dono, e a parte de leitura de V1.1f é do PR-1e1. Ferramentas: sondas locais com a biblioteca padrão e o git real, os testes novos e o CI do head. As varreduras de dependência e de workflow não foram rodadas: o delta não toca nenhum dos dois, e a leitura dele não achou segredo.
