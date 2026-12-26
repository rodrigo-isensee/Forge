---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-esperar-verde-so-com-pass
commit: 40321b9c9408c14e1cbef9553749b70ade586d3c
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-25
---
# Review de segurança: v052-esperar-verde-so-com-pass (PR 1755, E900.157)

Gatilhos: nenhum (a skill `esperar-estado` só lê o PR)

- ci: 40321b9c9408c14e1cbef9553749b70ade586d3c verde

afrouxamento real: não. Comparado com a develop (`be2b8b382`), nenhum caso medido passou de vermelho ou pendente para verde; nenhum hook, regra com ID, workflow ou teste existente foi afrouxado.

## Achados
- A1 (recomendado) skills/esperar-estado/SKILL.md:22 · não explorável: o verde pede um `pass` de qualquer check, sem olhar o nome; um check auxiliar em `pass` com a suíte em `skipping` sai `checks:0`, igual à develop. O merge não depende do laço. Dizer na tabela que o `0` pede conferir os exigidos.

## Sondas

## Respostas do brief
- **Algum resultado fora de `pass` ainda dá verde?** Sozinho, não, nos dois laços: sem uma linha `pass`, nenhuma lista medida sai `0` ou `3`. `skipping` e os nomes de espera só acompanham um `pass`; `fail`, `cancel`, vazio ou desconhecido na lista impedem o verde. A ressalva é o A1: o `pass` pode ser de um check que não é teste.
- **Algum caso que dava vermelho ou pendente agora dá verde?** Não. Em 968 listas de 1 a 3 linhas (16 tipos de linha), as mudanças foram só de `0`, `3` e `8` para `1`. Pela leitura vale o mesmo para listas maiores: a falha nova contém a antiga, e o verde pede uma condição a mais.
- **Alguma guarda ficou mais fraca?** Não. Check pendente de verdade segue segurando o laço, mesmo ao lado de resultado desconhecido. O `8` que virou `1` é o de resultado desconhecido só com linhas de espera, sem teste pendente. Na lista de mutantes anterior, a troca só acompanha o texto novo da linha, com as mesmas guardas e os mesmos testes.

## Detalhe dos achados
- A1: severidade informativa, esforço P, dono `tech-lead`. Já existia na develop e não é efeito deste PR.

## Provas e ferramentas
- CI do head: suíte (10 partes), mutação das duas listas do diff, instalação e catraca verdes; só `bateria` espera o parecer.
- Rodado aqui: `tests.test_esperar_estado` (30 testes, OK) e a comparação local do `awk` da develop com o do head, sem rede; o programa é idêntico nos dois arquivos.
- Riscos aceitos: nenhum. Ferramenta que faltou: nenhuma.
