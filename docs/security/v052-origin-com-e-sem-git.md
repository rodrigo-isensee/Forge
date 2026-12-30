---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-origin-com-e-sem-git
commit: 2f43dd3541375ac40edb99efd83e58a5c0f7eee7
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052, etapa E900.1126 (PR 2009)

Gatilhos: controle do Forge (hook de conformidade, registro de autoria do parecer)

- ci: 2f43dd3541375ac40edb99efd83e58a5c0f7eee7 verde

Resumo: a comparação passa a ignorar um único `.git` no fim do endereço, dos dois lados, e nada mais. É o que o dono decidiu em 30/12, e o PR não passa disso.

afrouxamento real: sim. O registro de autoria aceita um par de endereços que antes recusava: o mesmo endereço com e sem `.git` no fim. O motivo é a decisão do dono de 30/12 (I2312-2218), e o alcance é só esse par.

## Achados

## Sondas

## Detalhe dos achados
Lido: o diff inteiro do PR, a função alterada (`hooks/conformidade.py:4924`), o leitor do endereço (`hooks/conformidade.py:4945`), quem chama a função e o outro uso do leitor (`bin/forge-check:1631`).

**Endereço de outro repositório.** Não passa a ser aceito. A decisão antiga e a nova foram comparadas com o leitor real do hook, em 2.700 endereços gravados num arquivo temporário e cruzados dois a dois (6.165.289 pares de valores lidos). Entraram outro dono, nome, máquina, protocolo, usuário, porta e caminho local, e finais com barra, maiúsculas, espaço, `.git` repetido, caractere invisível ou parecido.

| Resultado | Pares |
|---|---|
| Passaram a ser aceitos | 430 |
| Desses, com diferença além de um `.git` no fim | 0 |
| Deixaram de ser aceitos | 1 (`.git` sozinho dos dois lados, que não é endereço) |

**Alcance da decisão.** A igualdade é de texto, como o dono a definiu: o hook não consulta o servidor. As outras conferências do clone (área liberada, pasta própria do git, uma só `url`) não mudaram. O `publicar` já tratava o `.git` do fim como opcional ao achar o PR (`bin/forge_pareceres.py:25`), e não mudou.

**Endereço vazio ou ausente.** Segue recusado, sem erro interno. Testes: `test_endereco_vazio_dos_dois_lados_nao_grava` e `test_sem_origin_recusa_sem_erro_interno`.

**Specs de mutação.** A `v049-e1819-3b.json` só acompanha o texto novo da linha e guarda as mesmas duas proteções.

## Riscos aceitos e ferramentas
Nenhum risco novo a aceitar: o afrouxamento é o da decisão do dono. Leitura estática, o módulo de teste da etapa (4 testes, verde) e a sonda local em pasta descartável, sem rede; suíte e mutação são as do CI. Sem varredor de segredos nem de código no ambiente; o diff foi lido inteiro e não traz segredo.
