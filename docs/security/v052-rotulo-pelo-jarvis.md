---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-rotulo-pelo-jarvis
commit: 7c62dbbbaf4fcd462d2e376a7b443f30bfba7bf0
parecer: aprovado
revisor: forge:security-engineer
data: 2027-01-02
---
# Review de segurança: v052 E900.1849 (PR #2106)

Gatilhos: controles do Forge (`docs/regras/`).

Lido: o diff inteiro de `5b1c87f5` a `7c62dbbb`, inclusive o commit que iguala `docs/security/_modelo.md` (feito por outra instância deste papel), e os textos vizinhos sobre o rótulo (`skills/briefs-e-conferencia/conferencia-da-entrega.md:17-18`, `docs/regras/R-DECISAO.md:32`, ADR 0018). Nenhuma suíte nem mutação rodou aqui.

CI do head: verde (run 53252954234, com as dez partes da suíte, as verificações longas e a instalação; catraca no run 53252954225). Pendente só o status que espera os pareceres.

afrouxamento real: não. A frase nova só acrescenta uma condição para pôr o rótulo, e os cortes na `R-COPIA` tiram explicação, não proibição. Nenhum hook, ferramenta, workflow ou item de `tests/config.json` muda.

## Achados
- A1 (recomendado) skills/briefs-e-conferencia/conferencia-da-entrega.md:18 · não explorável: o passo a passo do rótulo lista as condições do time e não cita a linha nova nem a `R-CONTRIB` nesse item; quem segue só ele pode esquecer a linha. A regra vale do mesmo jeito. Basta citar a `R-CONTRIB` ali.

## Sondas

## Detalhe dos achados
**Rótulo a mais pela leitura do texto.** Não achei leitura que o permita (`docs/regras/R-LIMITES.md:54`). A frase é só negativa: diz quando não pôr, não que a linha basta. As condições anteriores (três revisões aprovadas no head, cartão da ferramenta) ficam intactas. Antes, um afrouxamento real com as três revisões aprovadas não tinha freio escrito nesse item; agora pede decisão do dono. Um único `sim` já aciona o freio, porque a frase não pede que os três digam `sim`.

**Cortes na `R-COPIA`** (`docs/regras/R-LIMITES.md:64-67`). Seguem as duas proibições (copiar agentes ou skills para o projeto e editar o cache do plugin), o aviso ao usuário com a proposta de remover as cópias e o conserto por PR. Saíram a consequência "versão paralela", a finalidade da remoção e a menção de que o conserto chega pela atualização do plugin. Nada que era proibido passa a ser permitido.

**Main.** O começo do item não mudou: lá o rótulo segue do dono. A frase nova vem depois da parte da `develop` e da `homolog`, tem o time como sujeito e não abre nada para a `main`.

**Conferência automática.** O texto não promete nenhuma. O campo é lido por pessoa ou agente: a catraca só lê a linha `afrouxa:` (`tests/catraca.py:1648`), e o padrão dela não casa com `afrouxamento real:`, com `sim` nem com `não` (conferido com as duas formas). A linha nova, portanto, não dispensa nem exige rótulo por máquina.

**Modelos.** As duas cópias do modelo de segurança são idênticas byte a byte. A linha fica fora de `## Achados` e de `## Sondas` nos três modelos, com teste (`tests/test_modelos_parecer_avisos_2.py:87`). Fora do Forge ela é opcional, então nenhum projeto ganha exigência.

**A1**, severidade informativa, esforço P, dono `tech-lead`. Fora do delta deste PR: vira cartão, sem outra volta.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Limite conhecido, e declarado no corpo do PR: o cumprimento depende de quem põe o rótulo ler os três pareceres. Ferramentas: leitura estática e comparação de arquivos. O diff não traz credencial, dependência nem configuração.
