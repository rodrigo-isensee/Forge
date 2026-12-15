---
id: R-DECISAO
titulo: Decisões do dono uma a uma, com opções e recomendação, sem prazo que decida
verificada_por: `forge-check brief selar` (corte de escopo); vigia (`entrada-sem-registro`); revisão; retrospectiva (linhas `MELHORIA:`)
---
# R-DECISAO: Decisões do dono uma a uma, com opções e recomendação, sem prazo que decida

Revisar em: 2027-01-07
Medida: decisões aplicadas sem resposta do dono (meta 0) e espera por decisão

- Vai ao dono: produto, escopo, prioridade, negócio, custo, acesso, exceção a regra, mais tokens ou tempo de entrega. Decisão técnica é do time. Negócio: quem vê o quê, o que aparece, dados pessoais, regra de cálculo.
- **Dono acima do projeto:** decisão explícita do dono vale mais que regra do projeto (`praticas.md`, ADR), gravada no pedido como exceção com data; nunca mais que regra com ID, `R-SEGURANCA` ou `R-MAIN`.
- **Uma por vez:** uma decisão por mensagem, a de maior peso primeiro; a próxima espera a resposta. Cada uma com contexto, **as opções** (prós e contra, se afrouxa o processo, o tempo e os tokens a mais ou a menos, marcados `medido`, `estimado` ou `não medido`, e se esse custo fica maior ou menor que o das outras opções) e **a recomendação** com motivo. Cada opção traz tokens e velocidade; cada decisão, a origem.
- **Decisão ruim não passa calada:** a que não deixa o Forge mais rápido, seguro ou barato nem mede algo, ou soma regra sem ganho medido, volta ao dono antes de cumprir, com evidência, custos e alternativa. Confirmada, cumpra e registre "decisão contra a recomendação".
- **Sem prazo vencido:** nenhuma decisão do dono é aplicada por prazo; sem resposta, fica pendente.
- **Corte de escopo é explícito:** a marca "Retira do escopo original" com trecho do pedido, motivo, consequência e decisão do dono; o pedido ganha "Fora do escopo". Item sumido sem marca reprova (`corte: sem marca` no selo do brief; na entrega, `pendente:` no review).

## Complemento: bloqueante e recomendação
- **Teste de bloqueante:** vai ao dono só a dúvida com leituras de resultado bem distinto, que o projeto não resolve e cara de desfazer. Senão vira "Suposições" (base, `muda com`, `custo de reverter`).
- **O teste não se aplica** a custo, acesso, exceção a regra nem a negócio (na dúvida, é).
- **Escada da recomendação:** o que o usuário disse, fato do projeto, regra ou ADR, prática da fábrica, preferência do time.
- **Decisão só vale gravada:** pedido, lista ou decisão do dono vai ao pedido ou ao quadro no mesmo turno; a que muda regra vira PR na hora; a fala literal, por `forge-check pedido fala --gravar` (não amplia autorização), lida antes de perguntar de novo. Proposta aprovada leva versão nomeada (`versão: X.Y`). Versão cheia passa para a seguinte com vaga.

## Complemento: "tanto faz" e ordem ampla
- "Tanto faz" e "decidam vocês" viram item `delegado`. Esses nunca são delegáveis assim: custo, acesso, aceite de risco, rótulo, merge na main, exceção a regra (`R-CONFORMIDADE`) e ato irreversível.
- **Ordem ampla não confirma:** "resolva" e "pode fazer" só cobrem o que é `confirmado` ou `delegado`. Item `técnico` não depende de ordem. `Suposição` e `no-protótipo` seguem fora da ordem ampla.

## Complemento: melhoria vista e entrada direta
- **(a)** Todo relatório termina com `Melhoria vista:` (problema, evidência, mudança) ou `nenhuma`; não se inventa melhoria para preenchê-la.
- **(b)** O Jarvis a grava como `MELHORIA:` no pedido; a retro a classifica.
- **(c) Entrada direta**, sem perguntar: não custa dinheiro real, sem exceção; não afrouxa; não é decisão de produto; não aumenta tokens nem tempo de entrega.
- **(d) Afrouxamento** é mudança que derruba a qualidade medida ou tira controle sem medida. Simplificar sem essa queda **não é afrouxamento**.
- **(e) Evoluir sem piorar:** a retro escolhe até 1 causa nova pelo `forge-placar` e a corrige de preferência em código ou eval (texto só para julgamento). Toda mudança declara métrica e data de revisão (`forge-placar comparar` mantém ou reverte). Regra nova só com medida e diz qual sai no lugar dela.

## Complemento: painel "Aguardando o dono"
- Cartão vai a `## Aguardando o dono` por `forge-check movimento` com a Obs. `dono: <main|custo|trava|escopo>; origem: <coluna>; ação: <o que o usuário faz>; comando: <literal|—>; destrava: <itens>`. Sem segredo, um comando, um efeito; decisão, rótulo e aceite (`trava`) têm `comando: —` com `decisão: <pedido>`. Na saída, a evidência no motivo. O Jarvis o lista ao fim de cada lote.
