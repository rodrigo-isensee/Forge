---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-une-base
commit: ca6c9f3866fb77641608a173f52a4870b4a55b8a
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-28
---
# Review: v049, a cópia nova divide os blocos primeiro com a cópia base (E1.4194, review E1.4280)

## Parecer
Aprovado no PR 1903, sem achados.

- ci: ca6c9f3866fb77641608a173f52a4870b4a55b8a verde

afrouxamento real: não. O diff acrescenta uma fonte de leitura à união. Nenhuma recusa, trava ou código de saída do `forge-copia` mudou, as defesas U1 a U7 valem também para a fonte nova e nenhum teste perdeu asserção. Os dois mutantes do corte anterior só tiveram o trecho realinhado ao código novo.

## O que o brief pediu para conferir
| Ponto | Conclusão |
|---|---|
| O arquivo unido por inteiro na base não volta | Atendido. `unir_arquivo` só guarda o par inode e dispositivo depois do último trecho; `unir_pastas` pula esse par antes de olhar ou abrir o arquivo no principal. O que difere, falha ou une só o começo não é guardado e vai ao principal. |
| Tempo da criação dentro do teto | Atendido pelo código. O relógio começa uma vez em `unir` e o contador de entradas é o mesmo: 60 s e 200 mil entradas para as duas fontes somadas. Na rodada real do autor, a união levou 1,9 s. |
| Nenhum arquivo da base nem da cópia muda | Atendido. A fonte é aberta só para leitura, e a única chamada compara antes de unir, com a cópia nova como destino. O teste compara o conteúdo dos dois lados em cada passada. |

## Desvio: a base ausente sai sem a palavra `aviso`
Aceito. Não ter a cópia `base` é um estado normal, sem defeito a corrigir, e a linha ainda diz de onde vêm os blocos. Os testes de `tests/test_forge_copia_base.py` que proíbem `aviso` no clone sem defeito (linhas 446, 562 e 712) guardam um contrato que não devia mudar aqui. A base trocada por link, ou sem um `.git` que seja pasta dela, continua a sair como `aviso`.

## A medida de 12,6 MB
Ainda vale para o que a rodada mediu, com uma ressalva.
- A função que mudou depois, `base_da_uniao`, só decide se a `base` entra na lista de fontes. Chamei essa função no head revisado, só para leitura, com a `base` real: ela devolve a `base`, e a do principal devolve o repositório principal. São as mesmas duas fontes, na mesma ordem, da saída colada no PR.
- Ressalva: que a união em si não mudou depois da rodada é declaração do autor. A branch tem um commit só, então não há versão anterior para comparar, e eu não repeti a medida.
- É uma rodada só, no Forge. O número varia com o atraso da `base` e do principal em relação à develop, como o PR já diz.

## O que rodei
- `tests.test_forge_copia_unir` no head: 70 testes, OK.
- A suíte e a mutação são as do CI do head, incluídos `tests/mutantes/v049-copia-une-base.json` e `tests/mutantes/v049-copia-une-arvore-4.json`.

O diff soma 30 linhas novas em `bin/forge-copia`, dentro das 60 da etapa, e traz um comportamento só. O PR tem critério de reversão e fragmento em `changelog.d/`. Não verifiquei btrfs, usuário que não é root nem a cópia de um projeto real; o PR também os declara não testados.
