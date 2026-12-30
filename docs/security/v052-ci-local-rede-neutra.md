---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-ci-local-rede-neutra
commit: 3f50e04f856647c4de7fedc2676f2d933966bab6
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052, etapa E900.1061 (PR 1998)

Gatilhos: controle do Forge (conferência local que pode publicar status)

- ci: 3f50e04f856647c4de7fedc2676f2d933966bab6 verde

Resumo: a busca do PR e da base não obedece mais à configuração de rede da cópia, e a base é o commit que o GitHub informa. Todos os desvios de endereço e de nome sondados, que na develop levavam a uma base errada, agora param ou dão a base certa. Sobra um ponto que já valia na develop e não é de rede (A1).

afrouxamento real: não. A mudança só acrescenta recusas e troca a origem da base. A recusa de PR de fork e a do `--publicar` seguem iguais, e nenhuma conferência dos testes antigos saiu.

## Achados
- A1 (recomendado) scripts/ci-local:9 · a frase nova diz que a cabeça e a base são os commits que o GitHub informa, mas a leitura local deles ainda segue o estado do repositório da cópia. Já valia na develop. Fazer a função `git` nova ler os objetos sem esse estado, com um teste.

## Sondas

## Detalhe dos achados
Lido: o diff de `1fb8d5992..3f50e04f8` no script, nos testes e a função comum de rede, que não muda neste PR. As sondas rodaram o script da develop e o do head sobre a mesma montagem, com um PR que altera a própria bateria e `--publicar`.

| Família | Resultado no head |
|---|---|
| Endereço trocado, direto ou por inclusão condicional | recusa antes da busca |
| Mais de um endereço no `origin`, ou `origin` definido fora da config | a base certa |
| Tag ou branch com o mesmo nome da base, ou com nome de commit | a base certa |
| Referência simbólica no lugar da base local | a base certa |
| Opções de comparação da config | a diferença certa |
| Histórico cortado na cópia | para, sem ponto de partida comum |
| Config que só vale na pasta nova (programas, ganchos, filtro) | não roda, ou recusa |
| Estado local dos objetos e seleção de arquivos da cópia | ainda valem, como na develop (A1) |

**A1.** Severidade baixa, esforço P, dono: o autor do PR. Pede escrita no repositório da cópia. O alcance é o status `ci-local`, que é autodeclarado e não substitui o CI nem os pareceres. Não segura o PR: a mudança não cria nem aumenta o ponto, e fecha os caminhos de rede que davam o mesmo efeito. A correção cabe na função nova e segue o que a leitura de pareceres já faz (`bin/forge_pareceres.py:28`).

**O git dos passos é o comum.** Severidade baixa; já valia na develop e o cabeçalho do script diz isso. Não muda a base, a cabeça nem a diferença que o script lê; pode mudar o resultado de um passo.

**O `gh` escolhe o repositório pelos remotos da cópia.** Severidade baixa; já valia na develop. As duas leituras do `gh` resolvem o mesmo repositório, e o status vai para ele: o repositório verdadeiro não recebe status de outro PR. O que resta é a cópia escolher qual PR roda, o que quem grava a config dela já consegue por outros meios.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Rodados: o módulo de teste da etapa (15 testes, verde) e sondas em repositório, casa e remoto descartáveis, com `gh` falso; a escolha do repositório foi lida no `gh` de verdade com casa vazia, credencial falsa e sem saída para a rede. A conferência não rodou sobre PR de verdade e nenhum status foi publicado por ela. Suíte e mutação são as do CI. As ferramentas de varredura de segredo e de fluxo de CI não estão no PATH: lacuna registrada.
