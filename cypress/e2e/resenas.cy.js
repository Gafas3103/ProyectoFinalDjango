const COMENTARIO = 'Una tarde muy bonita con historias del pueblo.';

// entra a la pantalla de reseñas con el usuario de pruebas
function ingresar() {
  cy.visit('/resenas/');
  cy.env(['USUARIO', 'CLAVE']).then(({ USUARIO, CLAVE }) => {
    cy.get('#usuario').type(USUARIO);
    cy.get('#clave').type(CLAVE, { log: false });
  });
  cy.get('#ingresar').click();
  cy.get('#panel').should('be.visible');
}

describe('Reseñas', () => {
  beforeEach(ingresar);

  it('publica, edita y elimina una reseña', () => {
    // publicar
    cy.contains('#reserva option', 'Festival de la memoria').then(opcion => {
      cy.get('#reserva').select(opcion.val());
    });
    cy.get('#calificacion').select('5');
    cy.get('#comentario').type(COMENTARIO);
    cy.get('#guardar').click();
    cy.get('#mensaje').should('contain', 'Gracias, tu reseña fue publicada.');
    cy.contains('#lista tr', COMENTARIO).should('be.visible');

    // editar
    cy.contains('#lista tr', COMENTARIO).contains('button', 'Editar').click();
    cy.get('#calificacion').select('4');
    cy.get('#guardar').click();
    cy.get('#mensaje').should('contain', 'La reseña fue actualizada.');

    // eliminar: Cypress acepta solo el confirm() del navegador
    cy.contains('#lista tr', COMENTARIO).contains('button', 'Eliminar').click();
    cy.get('#mensaje').should('contain', 'La reseña fue eliminada.');
    cy.get('#lista').should('not.contain', COMENTARIO);
  });

  it('no deja publicar un comentario demasiado corto', () => {
    cy.contains('#reserva option', 'Festival de la memoria').then(opcion => {
      cy.get('#reserva').select(opcion.val());
    });
    cy.get('#calificacion').select('3');
    cy.get('#comentario').type('corto');
    cy.get('#guardar').click();
    // el navegador bloquea el envío: no aparece el mensaje de éxito
    cy.get('#mensaje').should('not.be.visible');
    cy.get('#lista').should('not.contain', 'corto');
  });
});