---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-une-deps
commit: 0c3dfde8a79ffa06ae23e20360dc3bd45d31ebbc
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-28
---
# Review: v049, a instalação própria divide os blocos com a da cópia irmã (E1.4190, review E1.4340)

## Parecer
Aprovado no PR 1914, sem achados.

- ci: 0c3dfde8a79ffa06ae23e20360dc3bd45d31ebbc verde

afrouxamento real: não. O diff acrescenta uma fonte de leitura à união e uma passada depois da instalação que deu certo. Nenhuma recusa, trava ou código de saída do `forge-copia` mudou. A união não grava a marca `.forge-deps` nem dispensa o comando de instalação ou o `deps --selar`. Nenhum teste perdeu asserção: o mutante do corte anterior só teve o trecho realinhado à função `pasta_da_uniao`, e `tests/test_testes_tocados.py` só ganhou o teste novo no mapa.

## O que o brief pediu para conferir
| Ponto | Conclusão |
|---|---|
| A irmã escolhida é a certa | Atendido. `irma_da_uniao` olha a pasta das cópias e um nível abaixo, só desce na pasta sem `.git` e deixa fora a própria cópia, `base`, `dono-*`, `-*` e `.lixo`. Entre as que têm a pasta do modelo, da mais nova para a mais velha pela data dela, vale a primeira com o lockfile igual byte a byte no mesmo caminho. É o critério do desenho. |
| O tempo da escolha conta no mesmo teto | Atendido. `unir_deps` lê o relógio antes da busca e passa o mesmo início à união: 60 s para as duas partes. O limite é conferido a cada pasta e a cada lockfile. |
| Sem irmã, ou com falha no meio, a cópia nasce | Atendido. Sem irmã, ou com a busca parada no teto, sai um aviso e a união segue só com o principal. Irmã que some ou vira link depois da escolha é pulada. `instalar` não lê resultado da união, e a espera recebe os mesmos argumentos de antes. |
| Conteúdo sem mudança | Atendido. A fonte só é aberta para leitura, e a chamada continua a ser a que compara antes de unir, com a cópia nova como destino. |

Dois detalhes conferidos na leitura:
- A pasta liberada pode ser um link. `raiz` e a cópia própria passam pelo caminho real antes da comparação, então a cópia não vira irmã dela mesma.
- `TimeoutError` é um `OSError`. A conferência do prazo fica fora dos blocos que engolem `OSError`, nos dois laços, então o teto não se perde.

## O que rodei
- `tests.test_forge_copia_unir_deps` no head: 49 testes, OK.
- `irma_da_uniao` do head, só para leitura, na pasta real das cópias, com `docs/reviews` no papel da pasta do modelo e um arquivo de `docs/` no do lockfile: escolheu uma cópia em 0,08 s. Com um lockfile que não existe, devolveu lista vazia e um aviso.
- A suíte e a mutação são as do CI do head, incluídos os dois arquivos `tests/mutantes/v049-copia-une-deps*.json`. Isso cobre os mutantes que o PR diz não terem rodado na máquina do autor.

O diff soma 74 linhas novas em `bin/forge-copia`, dentro das 150 da etapa, e traz um comportamento só. O PR tem critério de reversão e fragmento em `changelog.d/`.

Não repeti a medida de espaço do autor. Não verifiquei uma instalação de tamanho real, btrfs nem usuário que não é root; o PR também os declara não verificados.
