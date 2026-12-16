---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-promover-frontmatter-leitor
commit: ea9e892edbececf3315fb1107ab85fa5320ba4be
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-16
---
# Review de segurança: v049 (E1.2449, PR 1540, revalidação da volta E1.2436)

## Gatilhos
Gatilhos: controle da promoção develop -> homolog (conta dos pareceres em scripts/promover-homolog.py).

## Delta lido
`forge-check parecer delta` de c11f6ed6 a 427fa061: no domínio, `scripts/promover-homolog.py` e `bin/forge-testes` (o mapa ganha `test_promover_homolog`, sem efeito de controle); o resto é teste, mutante, fragmento e pareceres.

## Achados anteriores
- A1 (bloqueante): fechado. `frontmatter_limpo` corta só no LF (`scripts/promover-homolog.py:102`) e devolve falso quando a linha tem outro separador (`:103`); a conta lê o texto cru do git (`:151`, `:65`-`:72`), sem a troca de CR do modo texto. A S1 ficou presa em teste com os nove separadores (`tests/test_promover_homolog.py:291`), e o CRLF em toda linha segue fora da conta (`:302`).
- A2 (recomendado): fechado. A lista malformada passa a dar falso (`scripts/promover-homolog.py:110`), e `LeitoresConcordam` (`tests/test_promover_homolog.py:940`) prende o mesmo veredito do `ler_frontmatter` do forge-check em doze formas.

## O que foi conferido sem achado
- O separador que vem no fim da linha, sem nada depois, dá um pedaço só no `splitlines` e cai no `strip` dos dois leitores: mesmas chaves, nada some. Separador no começo ou no meio dá dois pedaços e falso. Toda falha da guarda continua caindo nos ramos que param a promoção.
- O `decode` com `replace` do modo cru não esconde chave: o byte inválido vira U+FFFD dentro do valor, sem cortar linha.
- Rodei `Pareceres.test_contrato_zero_com_separador_que_nao_e_lf_segue_parando`, `..._com_crlf_em_todas_as_linhas_segue_fora_da_conta` e `LeitoresConcordam`: OK. Suíte e mutação (as três specs do diff) verdes no CI do Revisar-sha (run 49688985626) e do head 427fa061 (run 49713344703), fora `bateria (espera parecer)`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: o delta da ferramenta, a leitura do código e os testes acima rodados no clone de revisão. Varreduras de segredo e de workflow não se aplicam (diff sem configuração nem credencial).
