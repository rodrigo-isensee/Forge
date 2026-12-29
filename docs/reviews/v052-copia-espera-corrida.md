---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-copia-espera-corrida
commit: 9d6b46ce66de2bde58e17e72293f8d70fd326dd5
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: v052, a espera sai do nome antes de ser apagada (E900.645, review E900.662)

## Parecer
Aprovado no PR 1938, sem achados. A limpeza de uma espera vencida não deixa mais um clone em curso promover uma cópia pela metade.

- ci: 9d6b46ce66de2bde58e17e72293f8d70fd326dd5 verde

afrouxamento real: não. Nenhuma recusa muda, e nenhum motivo novo leva a apagar uma espera no nome dela. O que passa a sair sem conferência é só o nome exato `apagando-<espera>`, que a própria limpeza cria depois de decidir apagar e que nunca é promovido. O nome parecido continua ficando, com teste.

## Toda ordem entre a limpeza e o clone
O clone acha a espera pelo caminho até o fim da cópia e pelo descritor da pasta depois dele. A promoção só olha o nome `<chave>-<16 hex>`.

| Quando a limpeza troca o nome | O que acontece com o clone |
|---|---|
| Antes de a cópia começar, ou no meio dela | O `cp` não acha o destino e sai com erro; a espera é abandonada. |
| Entre o fim da cópia e a conferência do caminho | O `lstat` do caminho falha; a espera é abandonada. |
| Durante o manifesto | Ou o caminho não abre, e o clone desiste, ou ele segue pelo descritor e escreve só na sobra. |
| Durante a gravação do registro | O registro vai pelo descritor e cai na sobra, que nunca promove. |
| Depois do registro | Sai uma espera inteira. Perde-se um ganho de disco, não a correção; já era assim. |

- **Clone que escreve durante a remoção:** a pasta não esvazia, a rodada diz que não conseguiu apagar, e a seguinte recolhe a sobra com a vista dela.
- **Troca de nome que falha:** nada é apagado, porque ela vem antes de qualquer remoção.
- **Sobra de mesmo nome já existente e cheia:** a troca falha, a espera fica inteira e as rodadas seguintes resolvem.

## Versão anterior da ferramenta
- **Clone anterior, limpeza nova:** protegido. O diff não toca `para_espera`; o conserto está todo do lado da limpeza e não pede nada do clone.
- **Limpeza anterior, qualquer clone:** a corrida continua até a limpeza ser a desta versão. Nenhuma mudança aqui alcançaria esse caso.
- **Volta à versão anterior com uma sobra no disco:** ela é tratada como nome fora do padrão, é recusada e fica. Nunca promove; só ocupa espaço até ser retirada à mão.

## Os testes por barreira bastam?
Sim. A proteção depende de como o clone acha a pasta, não de como os blocos são copiados, e o `cp` falso acha a pasta pelo mesmo caminho. A barreira ainda fixa a ordem ruim, que uma corrida ao acaso só pega às vezes.

O PR declara não ter verificado o `cp --reflink=always` de verdade. Medi isso num sistema de arquivos com reflink: 150 corridas por versão, com `para_espera` e `apagar_espera` reais, 240 arquivos e a limpeza em instante sorteado.

| Versão | Espera no nome, com registro e árvore incompleta | Limpeza |
|---|---|---|
| Base `5f4e31805a97da2431f437eac98514984f035793` | 12 de 150 | 72 apagadas, 78 com erro |
| Head revisado | 0 de 150 | 150 apagadas, sem sobra |

A medida chama as duas funções direto, sem o prazo de vencimento nem a promoção em si. Essa parte é a do teste por barreira, que passa pelo `deps --selar` inteiro.

## Os quatro testes que mudaram
- **Três** olham `apagando-<espera>` onde olhavam `<espera>`. É a troca do objetivo.
  - O da árvore que não sai também passa a exigir que o nome original não exista mais.
  - O do registro que sai por último mantém a ordem conferida, agora na sobra, e exige que os dois nomes sumam no fim.
  - O da vencida que não sai mantém a vista guardada depois da falha. A segunda rodada confere a linha da sobra e que espera, sobra e vista saíram.
- **O da árvore funda** só limpa também o nome novo no fim; nenhuma asserção muda.

Nenhuma conferência se perdeu.

## O que rodei
- `CloneEmCurso`, `LimpaEspera` e `EsperaVencida`, de `tests/test_forge_copia_deps.py`, no head: 31 testes, OK.
- A suíte e a mutação são as do CI do head, incluído `tests/mutantes/v052-copia-espera-corrida.json`, que o autor não tinha conseguido rodar.

O diff tem 22 linhas novas em `bin/forge-copia`, um comportamento só, com fragmento em `changelog.d/` e critério de reversão no PR.
