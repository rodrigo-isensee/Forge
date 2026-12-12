---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-parecer-sem-forma-de-chave
commit: 74c74e80a57c904d81255346df8498273c50deb5
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-12
---
# QA: v049-parecer-sem-forma-de-chave (PR 1420, E1.1649)

Código testado: 74c74e80. O head do PR avançou para f9ad9606, que só acrescenta o parecer de review (`docs/reviews/`); o código não mudou, por decisão do Jarvis. Diff da entrega: receita `skills/briefs-e-conferencia/envio-de-parecer.md` (item 5), classe `ReceitaDeEnvioSemFormaDeChave` (3 testes) e o fragmento do changelog. Não há parecer de QA anterior: escopo completo, sem delta a conferir.

- ci: 74c74e80a57c904d81255346df8498273c50deb5 verde

`gh api .../commits/74c74e80.../check-runs`: suíte 1 a 10 de 10, bateria (passos), (pareceres), (python 3.14), (verificações longas), instalação, teto de pulados, catraca (conferência) e árvore já provada na develop: success. Fora a espera do parecer, nada pendente nem vermelho.

## Achados
- A1 (bloqueante) tests/test_modelos_parecer_avisos_2.py:53 · test_padroes_lidos_pegam_a_forma_de_cada_classe só amostra 3 padrões (cabeçalho de chave privada, senha, caminho pessoal); sem amostra as chaves de serviço, a classe da frase da receita. Estrago no script e no parser sobrevive (3 mutantes). Some uma amostra por padrão.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Receita traz a frase do item 5 e manda descrever pela classe | test_receita_avisa_do_passo_segredo | frase removida | passou; cai sem a frase (mutante M1) |
| Receita não traz forma que o passo Segredo reprova | test_receita_nao_traz_padrao_que_o_passo_reprova | prefixo de chave de serviço, de nuvem, cabeçalho de chave privada, caminho pessoal | passou; cai com cada forma (M2a a M2d) |
| Padrões lidos do script pegam a forma de cada classe (AR-4: lê o script do repositório) | test_padroes_lidos_pegam_a_forma_de_cada_classe | parser vazio ou padrão quebrado | passou; cobre só 3 de 7 padrões (A1) |
| Passo Segredo passa sobre a receita | `scripts/verificar-contribuicao.sh` | n/a | passou: "nenhum segredo nem caminho pessoal no diff" |

## Cenários e resultado real
- `python3 -m unittest tests.test_modelos_parecer_avisos_2 tests.test_testes_tocados tests.neutralidade`: 227 testes, OK, 1 pulado (sandbox: /proc de outro namespace, teste alheio ao diff). A classe nova: 3 testes, OK.
- AR-5: o teste não chama Python; só lê arquivos do repositório (`ler("scripts", "verificar-contribuicao.sh")`), sem ambiente: AR-4 atendido.
- Vermelho antes do verde (`bin/forge-testes --vermelho c47babc86d60 --modulos test_modelos_parecer_avisos_2`): `contagem: não prova (passa na base)=4; prova (asserção)=1`. Só test_receita_avisa_do_passo_segredo cai na base. Os outros dois da classe são guardas de regressão (a receita da base não tinha forma de chave) e a prova deles é a mutação abaixo.
- Mutação à mão, em cópia descartável, um mutante por guarda, rodando a classe:
  - M1 receita sem o item 5: cai test_receita_avisa_do_passo_segredo (morreu).
  - M2a a M2d receita com prefixo de chave de serviço, cabeçalho de chave privada, caminho pessoal e token de forja: cai test_receita_nao_traz_padrao_que_o_passo_reprova (4 de 4 morreram).
  - M3a, M3b, M3c padrão do cabeçalho de chave privada, da senha e do caminho pessoal quebrados no script: cai test_padroes_lidos_pegam_a_forma_de_cada_classe (3 de 3 morreram).
  - M3d padrão de chave de serviço removido (a guarda de mínimo 7 cai): morreu.
  - M3e, M3f, M3g padrões da chave de serviço, da chave de acesso de nuvem e do token de forja quebrados no script: NENHUM teste cai; sobreviveram (A1).
- Plano antecipado: n/a, pedido de texto de receita sem especificação de usuário.

## Bloqueios
A1 devolve o pedido ao autor. Correção sugerida: uma amostra por classe em `amostras`, montada por concatenação como as demais, para o próprio teste não conter a forma.
