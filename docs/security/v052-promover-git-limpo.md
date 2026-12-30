---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-promover-git-limpo
commit: 8a6fac937d721ca4b4d99dab3ef13b9e1f4d5b3c
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052, etapa E900.1000 (PR 1987, volta 2)

Gatilhos: controle do Forge (script da promoção, chamado pelo hook de portão)

- ci: 8a6fac937d721ca4b4d99dab3ef13b9e1f4d5b3c verde

Resumo: o A2 e o A3 estão fechados. Nas sondas da classe inteira, nenhuma chave posta só na cópia mudou o repositório ou as branches que a busca lê, nem rodou programa.

afrouxamento real: não. O delta só acrescenta recusas e fixa o que a busca pede. A busca deixa de trazer as outras branches e as tags, que a promoção não usa. Nenhuma conferência saiu.

## Achados

## Sondas

## Detalhe dos achados
Lido: o delta `7496a1b51..8a6fac937` do script, os testes, as specs de mutação e o guia, mais a função comum de rede que a busca usa.

**A2 fechado** (`scripts/promover-homolog.py:138`). A S2 sai com 1 antes da busca, sem mostrar o endereço. O mesmo vale para a troca por include, por config.worktree, pelo endereço do próprio `origin`, pelo arquivo antigo de remoto e pelo ambiente. Teste: `test_endereco_trocado_e_recusado_venha_de_onde_vier`.

**A3 fechado** (`scripts/promover-homolog.py:141`). A S3 sai com 1, com o parecer reprovado na mensagem e a base certa, nas três trocas de mapa da sonda e nas cinco do teste `test_mapa_de_branches_da_copia_nao_vale`.

As sondas da volta 1 foram refeitas com uma adaptação: o endereço que elas trocam passou a ser o que o `origin` de brinquedo usa agora, o do manifesto.

**A classe inteira.** Cada chave foi posta sozinha, ou com a que a completa, numa cópia de brinquedo com a leva reprovada:

| Família | Resultado | Gravidade da sobra |
|---|---|---|
| Endereço, grupo de remotos, outro transporte, pacote de objetos | recusa antes da busca | nenhuma |
| Mapa de branches, tags, poda, referência simbólica local | base certa, ou para | nenhuma |
| Programas da rede, ganchos e apelidos | não rodam | nenhuma |
| Proxy, autoridade certificadora e verificação do https | valem os do usuário | nenhuma |
| Cabeçalho extra do https | o da cópia ainda vai ao servidor | informativa |
| Rede injetada pelo ambiente | ainda vale | baixa, já registrada na volta 1 |

**https sondado.** O autor declarou essa parte só lida. A sonda usou dois servidores locais com certificados de brinquedo, sem saída para a rede. Com o proxy trocado pela cópia, o git comum lê o outro servidor nas seis formas sondadas; a promoção lê o certo em todas.

**Cabeçalho extra: não segura o PR.** Ele chega só ao servidor já conferido e não troca o endereço, o certificado nem o caminho. Não achei caminho de ataque. A função comum o mantém de propósito, porque o CI guarda ali a credencial, e ela não muda neste PR.

**Ambiente: não segura o PR.** Quem controla o ambiente de quem promove já escolhe os programas que ele roda, e a cópia sozinha não chega a ele.

**Fora do delta.** As chamadas do `gh` não mudaram neste PR e não foram sondadas. Um ponto anterior ao PR, fora da busca, vai por cartão.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura do delta, o módulo de teste da etapa (15 testes, verde) e sondas locais em repositório, casa e remoto descartáveis; suíte e mutação são as do CI.
