---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-mutante-removido
commit: cf773ffdb3201833f056fb211a7efb906df8e69b
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-28
---
# Review de segurança: v049 (PR 1897, revalidação E1.4278)

Gatilhos: controle do Forge (catraca, check exigido do merge), analisador de entrada.

Lido: só o delta `c5f08ffb..cf773ffd` (`forge-check parecer delta`): `tests/catraca.py` e `tests/test_catraca.py`. A rodada anterior, reprovada, está no git em `104c169e`.

- ci: cf773ffdb3201833f056fb211a7efb906df8e69b verde

afrouxamento real: não. A regra só acrescenta recusa. O delta aperta mais: tudo o que a versão nova aceita como cobertura a anterior já aceitava, e nenhuma outra regra mudou. O rótulo é pedido só porque `tests/catraca.py` é protegido.

## Achados anteriores
- A1, fechado. `_mesmo_ponto` (`tests/catraca.py:1198`) exige sobreposição; encostar só vale quando uma das faixas é vazia (inserção). Teste: `test_troca_so_encostada_na_da_guarda_vizinha_nao_cobre`, nos dois sentidos.
- A2, fechado no caso apontado. O mesmo trecho só cobre quando a troca não existia na base (`_coberta`, `tests/catraca.py:1204`), e a base inclui as specs fora do diff. Teste: `test_mesmo_trecho_com_a_troca_em_outra_guarda_que_ja_estava_na_base_nao_cobre`, com a vizinha na mesma spec, mudando de spec e fora do diff. Sobra o limite abaixo.
- A3, fechado como pedido. O limite do espaço ou comentário está na docstring da regra e no corpo do PR.

**Sondas refeitas no head novo**, com as specs e o alvo reais, em repositório temporário. As quatro que passavam caladas agora barram com `R-QA`:

| Mutante retirado | Antes | Agora |
|---|---|---|
| `t6t3-mensagem.json`, "o worktree tem de ser absoluto" | calado | barra |
| `t6t3-mensagem.json`, "o worktree tem de existir" (o inverso) | não executado | barra |
| `lote-l08-e19.json`, "o tipo vem do brief" | calado | barra |
| `est-m12-atributos.json`, "valor recusa ponto e virgula" | calado | barra |
| `conferente-inconsistente.json`, "o nome do destino so de [a-z0-9-]+" | calado | barra |

## O limite declarado: não bloqueia
**O fato.** A substituta de mesmo trecho cobre sem que se julgue o ponto dela. Confirmei com dois casos reais (as duas últimas linhas da tabela): retirar o mutante e acrescentar um espaço no fim do `para` do vizinho faz a regra se calar. Na comparação em memória, 577 de 15368 mutantes avaliados têm um vizinho que permite isso. É, portanto, explorável por quem quer contornar.

**Por que basta declarado.**
- A retirada simples, por descuido ou pressa, agora barra. Contornar pede um segundo ato, sem outra razão de ser: mexer no mutante de outra guarda.
- Os dois atos aparecem juntos no diff das specs, que passa por review.
- O PR não abre esse caminho: antes dele, toda retirada passava. O limite está no corpo do PR.
- A regra implementa a correção mínima que este parecer pediu na rodada anterior.

Severidade: baixa. Quem: o autor de um PR, de propósito. O que ganha: a prova de uma guarda sai sem acusação da catraca.

**Se for fechar**, em cartão próprio (dono: tech-lead, esforço P): a substituta cobre um retirado só, de modo que dois mutantes do mesmo trecho não possam virar um. O realinhamento de um para um continua passando. Não ensaiei nem medi falso positivo dessa ideia.

Este parecer não aceita o risco em nome do usuário: conviver com o limite ou abrir o cartão é decisão dele (`R-DECISAO`).

## Outros restos, menores
Na mesma comparação, 63 mutantes ainda sairiam calados porque o único outro no ponto é uma inserção encostada ou um `equivalente`. São restos do desenho já conhecidos, sem mudança que os piore no delta. O mutante largo e a guarda que muda de arquivo seguem nos achados do QA e no corpo do PR.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Rodei só `tests.test_catraca.MutanteRemovido`: 26 testes, OK. Suíte e mutação valem pelo CI do head. Os números são da comparação em memória, um mutante por vez, não de execuções da catraca. Não refiz a medida de falso positivo do autor (60 e 25 merges). Nenhuma ferramenta de varredura foi usada: a revisão foi leitura e sonda local.
