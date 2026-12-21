---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-decisao-negocio-resto
commit: b10a4f4b979a96ae0abb196c898cadc1874ad7d0
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-20
---
# QA: v049, decisão de negócio só com o dono, resto (PR 1604, E1.3000)

Revalidação do parecer reprovado de 0d912de9. Diff do PR contra a `develop`: `agents/devops-engineer.md` (itens 2 a 6 encurtados; o item 6 traz agora a frase do teste de negócio da `kanban-scrum` por achado, com `(negocio)` ao dono pelo Jarvis, sem cartão), `tests/test_teste_de_negocio.py` (teste novo `test_o_devops_responde_ao_teste_por_achado`) e o fragmento de changelog. O delta 0d912de9..0153e168 (correção do autor) foi revalidado por instância anterior: A1 e A2 atendidos, mutante morto, vermelho antes do verde provado. O delta de 0153e168 até o head é só o merge da `develop` com o PR 1610 (teste instável alheio ao diff).

- ci: b10a4f4b979a96ae0abb196c898cadc1874ad7d0 verde

Leitura do `gh pr checks` do head: suíte 3.12 (10 partes), python 3.14, instalação, mutação (lista e specs do diff), verificações longas, teto de pulados, `catraca` e `catraca (conferência)` em sucesso; só `bateria (espera parecer)` pendente, que espera os pareceres.

## Sobre os achados anteriores
Nenhum achado aberto. O A1 anterior (frase do devops sem teste) está atendido; o A2 (fragmento de changelog dizendo o contrário do diff) também: o fragmento agora só cita o devops. Nota sem peso de bloqueio: o corpo do PR ainda descreve o passo 6 do `agents/jarvis.md`, que não está no diff; alinhar o texto antes do merge, a cargo do autor.

## Critério → teste → resultado
Sem especificação de UX nem `CA-n`: as obrigações vêm do corpo do PR e da `R-DECISAO`.

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| devops responde ao teste de negócio por achado, e `(negocio)` com sim ou dúvida vai ao dono sem cartão | `tests/test_teste_de_negocio.py::test_o_devops_responde_ao_teste_por_achado` | frase removida ou sem "sem cartão" | passou; mutante que apaga a frase morre (revalidado antes) |
| item 4 encurtado sem perder obrigação | `tests/test_achado_teto_doc.py`, invariantes de `tests/config.json` | invariantes do devops | passou |
| devops no teto de linhas | `tests/test_achado_teto_doc.py` | teto do arquivo | passou |

## Testes rodados
`python3 -m unittest tests.test_teste_de_negocio tests.test_achado_teto_doc` no head b10a4f4b9: `Ran 20 tests`, `OK`. A suíte inteira vale pelo check-run do CI acima. Vermelho antes do verde e mutação: provados na revalidação do delta 0d912de9..0153e168; o texto do devops e o teste não mudaram desde então.

## O afrouxamento do título
O título não traz `afrouxa-regra` e a `catraca (conferência)` passou: o afrouxamento não é real; o item 4 foi só encurtado e nenhum invariante de `tests/config.json` nem trecho de regra com ID saiu.

## Janela de carga
Rodada curta de testes afetados, sem medida de velocidade nem E2E; a janela não muda o veredito.

## Parecer
Aprovado. Os achados do parecer anterior estão atendidos, o teste novo guarda a frase, o CI do head está verde.
