---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-selar-promove
commit: 32fb100f1fc10c28b2f48b92f2fab80ac2ced9ff
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-22
---
# Review de segurança: v049 (E1.3339, PR 1658, P2c da cópia leve: `forge-copia deps --selar` promove a espera)

Um bloqueante (A1), de correção pequena: a âncora pode nascer com um arquivo de conferência que nunca bateu com o lockfile. P2.4, P2.7, P2.8 e P2.9 estão fechados. O `packages` vazio não é furo explorável além da D2 (A2).

Escopo: `bin/forge-copia` no diff `5a6daa60..32fb100f` (`conferir_espera`, `criar_e_abrir`, `ha`, `promover`, `selar`, `selar_esperas`, `main`) e o que ele reusa (`manifesto`, `confere`, `do_modelo`, `pelo_novo`, `travar`, `cruza_o_sandbox`).

## Gatilhos
Gatilhos: controle do Forge (classe C), comando que roda fora do sandbox, escrita da âncora que dá confiança às cópias, rename de pasta que o agente no sandbox escreve, dependência de terceiros reaproveitada.

## Achados
- A1 (bloqueante) bin/forge-copia:756 · critério mudou: agora há promoção (era o A5 do PR 1653, pré-requisito do P2c). A conferência relê o arquivo depois do walk e não o liga à `lista`: trocado no meio, a âncora nasce com um que não bate com o lockfile (S1). Exigir o sha256 dele igual ao da `lista`.
- A2 (recomendado) bin/forge-copia:726 · não explorável: `packages` vazio promove (reproduzido), mas quem escreve a espera já promove conteúdo adulterado com a conferência íntegra (risco aceito na D2). Recusar o campo vazio quando o do lockfile tem entrada além da raiz.
- A3 (recomendado) bin/forge-copia:799 · não explorável: disco cheio ao gravar a `.novo` deixa metade dela, e a chave fica presa até o P4; na `.uso` (:808), a saída diz `recusada` com a âncora já valendo. Falha segura. Apagar a `.novo` que esta rodada criou e não tratar a `.uso` como recusa.

## Sondas
- S1 · espera com a conferência adulterada e manifesto coerente; `ler_teto` dela devolve os bytes do lockfile (troca entre o walk e a releitura); `deps --selar` · espera: recusada, sem âncora · obtido: rc=0, `promovida`, âncora final gravada e conferência adulterada no modelo

## Detalhe dos achados
- **A1.** Evidência: `bin/forge-copia:756` (`lista, conf = manifesto(".", fp), ler_teto(arquivo, fp, TETO_ARQUIVO)`) e `:765`. Sem a troca, a mesma espera é recusada (`difere de`). Caminho: um processo do agente no sandbox põe na espera a conferência adulterada, com manifesto coerente; troca o arquivo pelos bytes do lockfile depois do walk e o restaura antes do uso pelas cópias. O modelo bate com a âncora, e cada cópia o aceita. O ganho é pequeno, porque a D2 já aceita conteúdo coerente adulterado; por isso a severidade é baixa. Bloqueia mesmo assim por requisito provado: a D2 só dá confiança com a conferência feita antes da promoção, e a seção 7 do desenho bloqueia promover "conferência que não bate". Correção mínima, depois de `:756`: recusar se a entrada `[arquivo, "f", ...]` da `lista` não existe ou se o sha256 dela difere de `hashlib.sha256(conf).hexdigest()`. Teste: a S1 na classe `Promover`; mutante que tira a comparação. Esforço P. Dono: tech-lead.
- **A2 (SUBCONJUNTO-JSON-DOIS-SENTIDOS).** Evidência: `bin/forge-copia:726`, em que o `all` de um objeto vazio é verdadeiro. Reproduzido: com `packages` vazio e sem os arquivos dos pacotes, a espera foi promovida e a cópia nova recebeu o modelo incompleto. Controle: com a conferência íntegra e um arquivo adulterado de forma coerente, a espera também foi promovida e chegou à cópia nova. Quem consegue o primeiro caso já consegue o segundo, que é pior; o campo vazio não acrescenta poder. O efeito próprio é integridade: um modelo incompleto diverge da instalação própria, que é o "reabre se" da D2. A igualdade nos dois sentidos recusaria legítimos, porque o gerenciador de pacotes omite a raiz e os opcionais de outra plataforma; por isso a correção mínima é só recusar o vazio. Severidade: baixa. Esforço P. Dono: tech-lead. Cabe na volta do A1; senão, segue no cartão já aberto.
- **A3.** Evidência: `bin/forge-copia:799` fica fora do `try` de `:800`, e `:808` vem depois do rename final de `:805`. Reproduzido com erro de disco cheio simulado: a rodada seguinte recusa por a `.novo` existir. Caminho de ataque: nenhum com ganho; a cópia instala a própria. Severidade: informativa. A correção não pode apagar uma `.novo` que já existia (o `O_EXCL` falha nela). Esforço P. Dono: tech-lead.

Ataques pedidos no brief:
- **P2.4 (fechado).** `promover` grava a âncora da `lista` devolvida por `conferir_espera` (`:767`, `:799`), sem outro walk. Sonda: espera trocada por link depois da conferência gera modelo que a cópia nova recusa, e ela instala a própria. Teste: `test_p2_4_mudanca_depois_da_conferencia_nao_entra_na_ancora`. O A1 é da conferência, não da origem da âncora.
- **P2.7 (fechado).** `:797` usa `lstat` por fd. Na corrida entre o `lstat` e o rename, um link novo dá `ENOTDIR` e uma pasta não vazia faz o rename falhar; nas duas sondas não houve âncora, e a `.novo` saiu. Testes: `test_p2_7_destino_ocupado_recusa`, `test_p2_7_ancora_existente_nao_e_trocada`.
- **P2.8 (fechado).** Ordem em `:799`, `:801` e `:805`. O modelo sem âncora final não é usado nem ancorado depois. Testes: os três `test_p2_8_*`.
- **P2.9 (fechado).** `os.rename` por fd, sem cópia, em `:801`; a `.novo` sai em `:803`. Teste: `test_p2_9_outra_montagem_recusa_sem_copiar`.
- **Métrica (âncora sem lista conferida = 0).** Vale para a lista contra o manifesto e a pasta; não vale para o arquivo de conferência enquanto o A1 estiver aberto.

Não afrouxa: a recusa antiga de `--selar` sem `--seco` era a falta desta função. O `cruza_o_sandbox` (`:821`) vem antes da trava (`:828`) e de toda escrita, e os destinos são abertos sem seguir link (`:772`).

Execução: `python3 -m unittest tests.test_forge_copia_deps` na cópia do head deu 77 testes, OK. A suíte inteira, a instalação e as sete specs de mutação estão verdes no CI do head (`gh pr checks 1658`); só `bateria (espera parecer)` está pendente. As trocas e os erros de disco das sondas foram simulados por gancho no processo, sem corrida real.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum novo; vale a D2 (espera e manifesto alterados de forma coerente antes da promoção). Limite: `selar` não recusa pasta de estado que passa por link, como faz o `fora_do_sandbox`; só importa se o dono apontar o estado para um link em área que o agente escreve, o que não é o padrão. Ferramentas: revisão estática manual, a suíte do arquivo e as sondas. Não usei varredor automático; o diff não toca workflow nem dependência.
