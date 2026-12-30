---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-ci-local-rede-neutra
commit: 96d47285c49020382ebb03d837286e0e6ca8eecb
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052, etapa E900.1092 (PR 1998, volta 1)

Gatilhos: controle do Forge (conferência local que pode publicar status)

- ci: 96d47285c49020382ebb03d837286e0e6ca8eecb verde

Resumo: o achado anterior está fechado no git do script. No ambiente dos passos a proteção nova chega em parte: melhora o que havia na develop, mas o texto promete um pouco mais do que ela cobre (A2, severidade baixa).

afrouxamento real: não. O delta só acrescenta proteção à leitura do script e à dos passos, e codifica o nome da base no endereço. Nenhuma recusa saiu, e nenhum caso sondado ficou pior do que na develop.

## Achados
- A2 (recomendado) scripts/ci-local:78 · o ambiente dos passos não leva todas as opções que o git do script usa (linha 76), e o cabeçalho (10-11) diz que os passos rodam com os objetos do PR. Já valia na develop. Levar as mesmas opções aos passos, com um teste.

## Sondas

## Detalhe dos achados
Lido: o delta `3f50e04f8..96d47285c` do domínio, só `scripts/ci-local`, mais o teste e a lista de mutantes que o acompanham.

**A1 da rodada anterior: fechado.** O git do script lê os objetos sem o estado local da cópia (`scripts/ci-local:75`, `:76` e `:391`). Provas: os quatro casos novos do teste da etapa, um por tipo de estado, cada um conferindo antes que o git comum se engana, e os mutantes de `tests/mutantes/v052-ci-local-rede-neutra-3.json`, verdes no CI. Sonda extra, com objeto gravado na cópia que não confere com o próprio nome: o script para, sem rodar passo nem publicar.

**A2.** Reproduzido em repositório descartável, com o script da develop, o do head e o do head com a correção proposta:

| Estado local da cópia | Passos na develop | Passos no head | Com a correção |
|---|---|---|---|
| nenhum (cópia honesta) | certo | certo | certo |
| commit trocado | errado | certo | certo |
| seleção de arquivos | errado | certo | certo |
| o tipo que falta | errado | errado | certo |

- Caminho: quem já grava no repositório da cópia faz um passo ler uma diferença errada, e a conferência local pode sair verde sem ter visto a mudança.
- Alcance: a cabeça, a base e a recusa do `--publicar` são do git do script e não mudam. O status `ci-local` é autodeclarado e não substitui o CI nem os pareceres.
- Severidade baixa, esforço P, dono: o autor do PR. Não segura o PR: o ponto já valia na develop, e o delta o reduz.
- Correção mínima: pôr em `OBJETOS_REAIS_NOS_PASSOS` as mesmas opções de `SEM_ESTADO_LOCAL`, com um caso no teste dos passos. Com ela o texto do cabeçalho e o do PR ficam exatos.

**Nome da base no endereço.** Codificado (`scripts/ci-local:647`), com caso para nome com barra e com caractere especial. Sem achado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Rodados: o módulo de teste da etapa (22 testes, verde) e as sondas acima, em repositório, casa e remoto descartáveis, com `gh` falso. O efeito de A2 foi medido na saída do git de um passo de prova, não na bateria de verdade. A conferência não rodou sobre PR de verdade. Suíte e mutação são as do CI. As ferramentas de varredura de segredo e de fluxo de CI não foram rodadas nesta volta.
