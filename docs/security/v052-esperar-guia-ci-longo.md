---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-esperar-guia-ci-longo
commit: c045c919d070575858e8681d986a623823caf1ed
parecer: aprovado
afrouxa: não
revisor: forge:security-engineer
data: 2026-12-25
---
# Review de segurança: v052, CI longo pelo vigia na skill `esperar-estado` (E900.254, PR 1782)

**Há afrouxamento real: não.** Comparado com a develop b1176a7f2: nenhuma regra saiu, e a saída verde do comando indicado exige mais do que a do laço que ele substitui.

Gatilhos: nenhum (texto de skill, teste, spec de mutação e fragmento; nada em `hooks/`, `bin/`, `.github/`, `docs/regras/` nem em caminho protegido da catraca). Parecer pedido pelo brief.

- ci: c045c919d070575858e8681d986a623823caf1ed verde

## Achados

## Sondas

## Respostas do brief
- **Algum texto novo leva a aceitar um PR sem conferência? Não.** A regra 6 (`skills/esperar-estado/SKILL.md:16`) só troca a forma de esperar; não autoriza merge nem dispensa parecer.
  - O `fim=verde` do vigia pede PR aberto e mesclável, todos os checks concluídos sem vermelho e cada exigido presente em sucesso (`bin/forge-vigiar-ci`, `veredito` e `main`). O laço anterior não conferia exigido ausente nem conflito.
  - Falta de parecer ou de rótulo sai `fim=espera` (3), nunca verde.
  - O caso novo do texto, PR sem check nenhum, sai `fim=erro` (2), e a regra diz que o CI não nasceu. Não há leitura dele como sucesso.
- **Algum texto leva a rodar comando que não devia? Não.** O comando novo é `forge-vigiar-ci 123`, com número literal: só lê o PR e as regras da branch de destino, sem custo, e grava só o batimento local. O passo seguinte, `gh run list --branch <branch>`, também só lê. "Relance" é o vigia, não o CI nem o envio.
- **O subagente ganhou permissão de deixar processo em segundo plano? Não.** A frase que o exclui da regra 6 segue igual, e a proibição da regra 4 também.
- **Alguma regra saiu da skill? Não.** As sete frases encurtadas, uma a uma:
  - regra 5: saiu "lendo o arquivo"; continua mandando usar o `desde` gravado nele e proibindo `kill -0`;
  - "Troque `123` pelo PR": só redação;
  - `fim=MERGED`: mesma ordem, limpeza e relatório;
  - `fim=CLOSED`: "por conta própria" virou "sozinho"; a proibição de reabrir fica;
  - lançamento do envio longo: só redação; a restrição a variáveis fica;
  - espera do log: o caminho literal nas 3 vezes fica;
  - `fim=teto` do envio: "sem encerrar o turno" virou ponteiro para a regra 4, que traz a proibição inteira em destaque; o código 1 está na regra 2.
- **O laço sem teto** continua em `envio-longo.md`, só para onde o vigia não existe; esse arquivo não muda.

## Teste e spec
- O teste novo carrega o vigia da própria cópia com as leituras de rede, de git e a gravação do batimento trocadas por dublês: não acessa o GitHub nem escreve em disco. Rodado aqui: 3 testes, `OK`.
- A frase e o número da regra vêm do vigia em execução; se ele mudar, o teste cai.
- A mutação das specs do diff e a suíte (10 partes) estão verdes no CI (run 51856151463), e a catraca também (run 51856151529).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usados: leitura do diff, do vigia e de `envio-longo.md`; o teste do diff; o CI. O varredor de segredos não está no PATH desta estação: lacuna registrada; na leitura do diff não há credencial.
