---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-hook-git-limpo
commit: 12486b4546813f2fef6afb9881c184fc34aae634
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: v052, o hook de parecer lê o remoto pelo git comum (PR 1986, volta 1)

## Achados
- A2 (bloqueante) bin/forge_pareceres.py:23 · a parte do usuário, nas formas ssh, ainda aceita endereço que o git lê de outro jeito; o hook passa e a leitura não fica presa ao repositório esperado. Já existia na base; o requisito da etapa pede que não ocorra. Reproduzido no hook.

## Sondas
- S1 · promoção honesta em cópia de brinquedo, origin ssh com esquema e usuário fora da forma normal (duas variantes) · espera: rc=2, recusa pelo origin · obtido: rc=0, sem recusa, nas duas
- S2 · a mesma promoção, origin ssh sem esquema e usuário fora da forma normal · espera: rc=2, recusa pelo origin · obtido: rc=0, sem recusa

## Delta lido
`forge-check parecer delta docs/reviews/v052-hook-git-limpo.md`, intervalo 3e71d7433b96..12486b454681: `bin/forge_pareceres.py`, `hooks/parecer.py`, o fragmento, as duas specs de mutação e os dois módulos de teste.

- A1 (fontes de config diferentes na conferência e na leitura): resolvido. O endereço é lido sem e com a config do ambiente, e as duas leituras precisam dar o repositório do manifesto (`hooks/parecer.py:1091`). Cada leitura tem teste e mutante próprios.

## Parecer
Reprovado pelo A2.

- A2, correção mínima: na forma comum, a parte do usuário passa de uma lista de caracteres proibidos para uma de permitidos (letras, dígitos, `.`, `_` e `-`), nas duas formas ssh. No https, a senha pode seguir com a regra atual, em alternativa separada. A lista de proibidos deixa passar toda regra de leitura do git que não foi lembrada. Pede teste das três variantes em `EnderecoLido` e mutante da classe nova. O detalhe das sondas foi entregue no relatório.
- Usos da forma comum: `repositorio_do_remoto` recusa mais. Em `origin_do_forge`, o `origin` da cópia fora da forma conta como o do Forge, e os três usos dele ficam iguais ou mais restritos. Só a comparação extra com os clones da área deixa de contar um clone de endereço malformado, que é da área do próprio usuário; sem efeito prático.
- Recusas: prazo vencido, falta de credencial e erro geral têm texto próprio, com o caminho de volta, sem o erro cru nem o endereço. O registro do git fica numa pasta temporária que some no fim. A leitura com código 0 não é recusada pelo registro.
- Testes: os 15 do módulo passam. As formas legítimas https e ssh estão cobertas.

- afrouxamento real: não

Motivo: na conferência do endereço, a forma comum só recusa mais e a segunda leitura só acrescenta recusa; o texto novo não muda o código de saída. O A2 já existia na base.

Rodado aqui: `python3 -m unittest -v tests.test_hook_parecer_git_limpo`, 15 testes, OK. O CI deste commit ainda rodava; a reprovação não depende dele.
