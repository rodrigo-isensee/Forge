---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-entrega-grava-so-enviada
commit: e6f68abaf3a299c32ebfc805a41ece4bbde690ce
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-22
---
# Review: v049-entrega-grava-so-enviada (PR 1666, E1.3417)

## Achados
- A1 (recomendado) docs/regras/R-PROVA.md:16 · A regra diz que a ferramenta grava "com tudo cumprido" e não cita a condição nova: o head na ponta da branch no origin. Falta também na ajuda do `entrega --pedido` e na skill briefs-e-conferencia (`conferencia-da-entrega.md`).
- A2 (recomendado) bin/forge-check:13339 · Com a branch apagada no origin depois do merge, a mensagem manda "envie a branch", o que recriaria uma branch já integrada. Sugestão: acrescentar "se ela já foi integrada e apagada, não há o que gravar".
- A3 (recomendado) bin/forge-check:13341 · Com o origin à frente só por um parecer, o head entregue já foi enviado e mesmo assim é recusado. A mensagem oferece "envie ou traga", mas ali só trazer resolve. Sugestão: separar o texto de origin à frente do de head não enviado.

## Parecer
Aprovado, com três recomendações que não devolvem o PR. Li o diff inteiro de `fdfd46634` a `e6f68abaf`.

### Perguntas do brief
- **Reusa `remoto_da_branch` sem duplicar regra? Sim.** `recusa_da_gravacao` só interpreta o par que a função devolve. O nome exato da ref, o tempo esgotado e a queda para a ref local continuam num lugar só. A função nova recusa quando a leitura não foi conferida, e por isso a ref de rastreio não serve de prova.
- **As mensagens dizem o que fazer? Sim, com duas ressalvas.** Cada uma dá o motivo, avisa que nada foi gravado e aponta uma saída. As ressalvas são o A2 e o A3.
- **Algum fluxo legítimo passa a recusar? Três casos, nenhum bloqueante.** Rodei cada um num repositório temporário:
  - **Branch apagada no origin.** Se o head já está na develop, a conferência já recusava antes, por intervalo vazio. Se não está (caso do squash), antes gravava e agora recusa. O `forge-check pr` exige a linha antes do merge, então a gravação tardia não faz parte do fluxo.
  - **Cópia sem rede ou sem origin.** Agora recusa. É a falha fechada que o desenho pediu (A2 do cartão), e `--sem-gravar` continua conferindo.
  - **Origin à frente só com parecer.** Agora recusa até a cópia trazer a branch. No Forge, na etapa `codigo`, a prova do CI já exigia o head do PR igual ao entregue. O efeito novo fica nos projetos e nas outras etapas. O escopo pede a ponta lida no origin, então o código faz o que foi pedido.

### Afrouxamento
**Afrouxamento real: não.** O diff só acrescenta uma recusa. Nenhuma guarda, teste ou mutante saiu, e `--sem-gravar`, `--so-leitura` e o head já gravado se comportam como antes. O rótulo `afrouxa-regra` está no PR desde 2026-12-22 20:40 UTC, antes deste parecer, posto pela conta `rodrigo-isensee`. O Histórico do pedido registra que não foi o time; a linha do tempo do GitHub só mostra a conta.

### Checklist
- **Tamanho (H1).** 17 linhas novas e 1 trocada em `bin/forge-check`; um comportamento.
- **Testes.** À mão, só a classe `Entrega`: 19 testes, OK. Os cinco novos exercitam o comando inteiro contra um origin local, sem rede, e cobrem os três ramos de recusa.
- **Mutantes.** O log do job `mutação (specs do diff)` mostra os seis declarados mortos. O `forge-mutante --cobertura` lista as cinco condições mudadas como cobertas, e o `--conferir` acha o trecho da spec no lugar.
- **Commits e fragmento.** Dois commits coerentes, e o fragmento do changelog descreve a mudança.

- ci: e6f68abaf3a299c32ebfc805a41ece4bbde690ce verde
Do `gh pr checks 1666`: tudo concluído e verde; só `bateria (espera parecer)` está pendente, à espera dos pareceres.
