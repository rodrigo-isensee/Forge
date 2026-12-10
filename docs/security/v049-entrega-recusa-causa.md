---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-entrega-recusa-causa
commit: e6003ba6cad5e40de3113a196ab259b766f10079
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-08
---
# Review de segurança: v049 (PR 1336, E1.1044)

Gatilhos: controle do Forge (bin/forge-check, saída lida por modelo e pelo hook parecer)

Escopo lido: `bin/forge-check` de 45603a33 a e6003ba6 (`causa_da_recusa`, `base_do_repositorio`, `comparar_com_o_forge`), os testes da classe `EntregaDiziACausa` e o JSON de mutantes da branch.

Conclusão: aprovado. Todo valor que vem de fora (nome da branch, pasta, `--base`, `--base-sha`) chega à saída por `nome_seguro(sem_controle(...))` ou `caminho_impresso` (bin/forge-check:12216, :12466, :12469); a única exceção é a ref padrão, constante (`BASE_PADRAO_PROCURADA`, :12446), sem entrada do usuário. Os campos do brief selado (Base, Base-sha) entram só pelo nome do campo, nunca pelo valor. `base_do_repositorio` mudou o retorno para tupla e tem um único chamador (:12463), já ajustado: não há caminho que leia a tupla como sha (falha aberta descartada). O estado devolvido continua `erro`, que vira só o aviso `versão não conferida` (:12537), sem mudar rc nem veredito. A ref segue para o git por `sha_do_commit`, com `--end-of-options` (:2722), sem injeção de opção.

## Achados

## Sondas

## Detalhe dos achados
Sem achado. Sondas de controle (não provam bloqueante, por isso fora do bloco): `causa_da_recusa` com branch e pasta contendo quebra de linha, U+2028 e U+202E devolve uma linha só, sem caractere de controle; `comparar_com_o_forge` com `--base` contendo quebra de linha e ESC, e com `--base-sha` contendo quebra de linha, ESC e U+2028, devolve texto entre aspas, sem caractere de controle; sem `--base`, cita a ref padrão entre aspas.

Testes: `python3 -m unittest tests.test_forge_check_entrega.EntregaDiziACausa` com FORGE_SUITE_PROCS=1, 7 testes, OK. CI do head e6003ba6: tudo verde fora a parte 8/10, que caiu em `tests/test_pre_envio_brief.py:102` porque a pasta temporária sorteada do CI continha `d2` (o teste procura a substring `-d2` na saída inteira); alheio ao diff. A suíte inteira fica no CI que roda de novo com o envio dos pareceres.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática, sondas locais em Python isolado e a classe de testes nova; varredura de segredos e de workflow não se aplica (o diff não toca segredo nem workflow).
