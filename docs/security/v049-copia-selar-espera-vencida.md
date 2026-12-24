---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-selar-espera-vencida
commit: 9f40ad6664c98d947d9651cfba55b615ab5c87b7
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-23
---
# Review de segurança: v049 (E1.3506, PR 1685)

- ci: 9f40ad6664c98d947d9651cfba55b615ab5c87b7 verde

Aprovado, sem achado. Em nenhuma sonda a remoção saiu da pasta de esperas, e nada que o agente escreve muda a idade da espera.

**Afrouxamento real: não.** O PR apaga mais, mas não aceita mais: a espera que fica continua recusada, e vencer só leva ao apagar, nunca ao `promover` (`bin/forge-copia:1040-1043`). Nenhuma regra, trava ou teste protegido muda. A troca no mutante da "espera sem registro fica de fora" só acompanha a linha nova.

## Gatilhos
Gatilhos: controle do Forge (classe C), remoção de arquivos por comando que roda fora do sandbox, em pasta que o agente escreve.

## Ataques pedidos
- **`.vista` plantada:** posta dentro da espera, ao lado dela e na casa, com data de 1970, não contou. A idade veio da vista criada na pasta das âncoras (`:893`), que o sandbox não deixa escrever: o `selar` recusa se as duas pastas se cruzam. A posta ao lado é só um nome fora do padrão, que fica.
- **Link:** a espera que é link sai por `unlink`, com o outro lado intacto. Links, link duro e FIFO dentro da vencida: ela saiu e a pasta marcador ficou igual. `deps-espera` ou a pasta das vistas como link: a rodada recusa com rc=1 e nada sai.
- **FIFO:** como espera, sai por `unlink`; como vista, não pendura, a espera fica e a linha traz o aviso (`:916`).
- **Data forjada:** o mtime da espera, antigo ou novo, não muda nada. A vista com data no futuro só faz a espera ficar mais tempo.
- **Troca entre a conferência e a remoção**, em três pontos: por link antes do apagar, saiu só o link; por link entre o `lstat` e o `open`, a abertura recusou e a vista ficou; de arquivo para pasta entre o `lstat` e o `unlink`, o `unlink` recusou. O marcador ficou intacto nos dois casos de link, e a pasta, no terceiro.
- **Vista de outro projeto:** a rodada em A não toca a vista nem a espera vencida de B (`test_rodada_num_projeto_nao_toca_a_vista_nem_a_espera_vencida_do_outro`).
- **Dentro do sandbox:** recusa com rc=2, e nada sai.

## O que sobra, sem ser achado
- **Vista órfã:** a espera que some no meio da rodada, ou que o agente apaga depois, deixa a vista. Com 1000 esperas vazias nasceram 1000 vistas vazias no estado, sem linha na saída. Custa só entradas no disco, e a limpeza é a P4.5, que o PR declara fora. Reusar o nome só adianta a saída da espera de quem o reusou.
- **Escrita que termina depois do prazo:** o `registro.json` gravado entre a conferência e o apagar não salva a espera. Perde-se cache, que a instalação seguinte refaz, e a criação automática de espera segue desligada (`ESPERA_AUTOMATICA`).

## A recusa por R-VERIFY no trabalho do autor
Não vejo contorno, com um limite: o comando recusado não está no repositório nem no pedido, e não o li; tenho só o relato (`docs/pedidos/v049.md`, 23/12 16:24).
- O diff tem seis arquivos: o programa, os testes dele, três specs de mutação e o fragmento. Nenhum é prova da suíte, hook, workflow, configuração ou catraca, e nenhuma linha dele cita a marca da prova.
- O que a trava protege é a gravação da prova da suíte. O Edit não escapa dela: o caminho do arquivo passa pela mesma guarda (`hooks/conformidade.py:2241`), e o alvo era `bin/forge-copia`, que cabia ao autor editar.

## Execução
As 12 sondas rodaram com o `deps --selar` real, em pasta temporária com HOME e estado próprios; as trocas no meio foram simuladas por gancho no processo, sem corrida real. Passaram também os 34 testes de `EsperaVencida`, `PorProjeto` e `LimpaEspera`. No CI do head, a suíte, a instalação e as três specs de mutação do diff estão verdes; só a `bateria` está pendente, à espera dos pareceres.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: revisão estática manual, os testes e as sondas. Não usei varredura de segredo nem de dependência; o diff não toca workflow nem dependência.
