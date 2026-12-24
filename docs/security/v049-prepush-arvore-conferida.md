---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-prepush-arvore-conferida
commit: 74ce0986ab4d1888bdd93ce0da27e135f0d97e07
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v049 (E1.3909, PR 1723)

Afrouxamento real: não. O delta só acrescenta recusas: toda entrada marcada do índice passa a valer "não limpa", e a lista de não rastreados deixa de seguir o monitor da configuração da cópia. Nenhum bloqueio sai do gancho.

Revalidação da volta. Delta lido: `415bcebfa..74ce0986a` (o trecho de `.githooks/pre-push`, o teste, as duas specs de mutação e o fragmento). O trecho do gancho é igual ao patch entregue ao dono, linha a linha, e o modo do arquivo não mudou.

## Gatilhos
Gatilhos: gancho de envio (`.githooks/pre-push`, arquivo protegido)

## Achados
- A3 (recomendado) changelog.d/v049-prepush-arvore-conferida.md:2 · não explorável: "a leitura não depende da configuração da cópia" diz mais do que o código garante; vale para o monitor de arquivos e as marcas do índice. Correção: restringir a frase a esses dois casos.

## Sondas

## Detalhe dos achados
**Achados anteriores**
- A1 (bloqueante): fechado. `.githooks/pre-push:282-283` recusa toda entrada de marca diferente da comum. Provas: `test_entrada_marcada_nao_e_limpa`, `test_arquivo_marcado_e_mudado_nao_vira_prova` e `test_teste_quebrado_no_commit_e_bom_no_disco_nao_vira_prova`, que cobrem as sondas S1 e S2 da rodada anterior.
- A2 (recomendado): fechado. `.githooks/pre-push:303` leva a mesma opção das outras leituras da árvore. Prova: `test_gancho_inteiro_nao_segue_o_monitor_da_config`, com o gancho inteiro nos três modos.

**Perguntas do brief.** Na dúvida, a árvore é tida como não limpa em todos os caminhos? Sim: os quatro usos (linhas 438, 457, 575 e 726) passam por `arvore_limpa`, e índice ilegível, entrada marcada, entrada que não é arquivo nem link e `status` que falha valem "não limpa". Sobra prova verde gravada sem leitura inteira? Não nos casos que os achados anteriores apontaram. O limite que resta é o do próprio git, que compara arquivos pelos metadados conforme a configuração da cópia (A3).

**A3.** Severidade informativa; esforço P; dono: tech-lead. É precisão de texto: a prova é local, fica na conta do próprio usuário e não decide o merge, que segue com a bateria do CI sobre o commit.

**Conferido em repositório descartável:** as duas marcas, sozinhas e juntas, em três configurações de idioma; checkout parcial; nome de arquivo com quebra de linha e byte inválido; arquivo anunciado sem conteúdo no índice; arquivo novo com a listagem desligada na configuração. Todos os casos sujos ou marcados dessa lista deram "não limpa", e a árvore comum continuou limpa. Com 20 mil arquivos, a conferência levou 0,31 s.

**CI do head:** as dez partes da suíte, o teto de pulados, as duas specs de mutação, a instalação e as verificações longas estão verdes. Só está pendente o rótulo da `catraca`, que é do dono.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, teste do diff rodado aqui (14 casos verdes), análise estática do shell sem aviso, sondas nas duas funções do gancho. A varredura de segredos não foi rodada aqui; a do CI cobre.
