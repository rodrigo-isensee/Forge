---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-selar-promove
commit: c3f9efd5c755c8e43cd2f05d3f15ecbd594483db
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-22
---
# Review de segurança: v049 (E1.3367, PR 1658, revalidação da volta 2)

- ci: c3f9efd5c755c8e43cd2f05d3f15ecbd594483db verde

Aprovado. O bloqueante A1 fechou: a S2 agora é recusada. A citação pela cópia mais próxima aceita um caso que antes recusava, e esse caso não deixa passar instalação incompleta.

Delta lido: `forge-check parecer delta`, `f3c25206..c3f9efd5` (no domínio, só `bin/forge-copia`), mais os testes e os mutantes dele. O código é o do `62c752db`; depois dele só mudou o parecer de devops. O resto do parecer anterior segue valendo e está no git.

## Gatilhos
Gatilhos: controle do Forge (classe C), comando que roda fora do sandbox, âncora que dá confiança às cópias, dependência de terceiros reaproveitada.

## Achados
- A3 (recomendado) bin/forge-copia:843 · não explorável: segue aberto, sem mudança no delta: a `.novo` que sobra de disco cheio prende a chave, e a falha na `.uso` (:852) diz `recusada` com a âncora já valendo. Falha segura; o corpo do PR o leva a um segundo PR.

## Sondas

## Detalhe dos achados
Estado dos achados anteriores:
- **A1:** fechado. Em `bin/forge-copia:796` a comparação passou a exigir o tipo `"f"`, além do nome e do sha256, como pedido. A S2 virou `test_conferencia_link_trocado_por_arquivo_na_releitura_recusa`, com o mutante que tira o tipo; a S1 segue recusada pelo teste dela.
- **A2:** fechado na volta 1, sem mudança.
- **A3:** aberto, recomendado. Severidade: informativa. Esforço P. Dono: tech-lead.

Citação pela cópia mais próxima (`bin/forge-copia:753`):
- **O que passou a ser aceito:** a entrada opcional do topo que falta no instalado quando todo presente que cita o nome tem, no lockfile, uma cópia mais próxima. Antes, bastava alguém citar o nome para recusar.
- **Por que não deixa passar modelo incompleto:** a cópia mais próxima passa a ser a citada. Se ela falta, recusa (`test_t12_a_copia_aninhada_que_falta_recusa`), salvo se for de outra plataforma. Sem cópia aninhada, vale a de cima (`test_t13_sem_copia_aninhada_vale_a_da_pasta_de_cima`). A entrada que não é opcional segue recusando sempre que falta.
- **Quem controla a entrada:** a busca lê só o lockfile, que o sha256 prende à chave, e o arquivo de conferência. Mudar o lockfile muda a chave. O custo por citação é limitado pela profundidade da pasta.
- **Comparação da regra antiga com a nova:** 200.000 pares sintéticos de lockfile e conferência, com um oráculo de resolução escrito à parte. A nova aceitou 19.826 que a antiga recusava e não recusou nenhum que a antiga aceitava. Em nenhum aceito faltava entrada obrigatória, nem opcional desta plataforma usada pela raiz ou por um presente.
- **Limite da comparação:** cobre até um nível de aninhamento e um pacote local, com semente fixa.
- **Limite já conhecido:** a guarda confia no que o arquivo de conferência diz ter instalado; pacote ausente ou adulterado no disco com conferência completa segue sob a D2.

Execução: `python3 -m unittest tests.test_forge_copia_deps` no head deu 93 testes, OK. No CI do head (`gh pr checks 1658`), os 35 checks executados passaram, com a suíte e a mutação do diff; 5 foram pulados (4 são do push na develop e 1 é a cobertura informativa), e só a `bateria` está pendente, à espera do parecer. A troca da S2 é simulada por gancho no processo, sem corrida real.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum novo; vale a D2. Ferramentas: revisão estática manual, os testes do arquivo e a comparação acima. Não usei varredor automático; o delta não toca workflow nem acrescenta dependência.
